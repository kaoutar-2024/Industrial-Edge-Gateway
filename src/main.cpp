#include <modbus/modbus.h>
#include <mosquitto.h>
#include <sqlite3.h>
#include <iostream>
#include <thread>
#include <chrono>
#include <string>
#include <atomic>

static void acknowledged(mosquitto*, void* data, int mid) {
    static_cast<std::atomic<int>*>(data)->store(mid);
}
int main() {
    sqlite3* db=nullptr;
    if(sqlite3_open("queue.db",&db)!=SQLITE_OK) return 1;
    sqlite3_busy_timeout(db,3000);
    if(sqlite3_exec(db,"CREATE TABLE IF NOT EXISTS queue(id INTEGER PRIMARY KEY, payload TEXT)",nullptr,nullptr,nullptr)!=SQLITE_OK) return 1;
    auto* plc=modbus_new_tcp("127.0.0.1",1502);
    mosquitto_lib_init();
    std::atomic<int> ack{-1};
    auto* mqtt=mosquitto_new(nullptr,true,&ack);
    if(!plc || !mqtt) return 1;
    mosquitto_publish_callback_set(mqtt,acknowledged);
    while(true) {
        if(modbus_connect(plc)==0) {
            uint16_t values[2];
            if(modbus_read_registers(plc,0,2,values)==2) {
                std::string payload="{\"temperature\":"+std::to_string(values[0]/10.0)+",\"pressure\":"+std::to_string(values[1]/10.0)+"}";
                sqlite3_stmt* s=nullptr;
                if(sqlite3_prepare_v2(db,"INSERT INTO queue(payload) VALUES(?)",-1,&s,nullptr)==SQLITE_OK) {
                    sqlite3_bind_text(s,1,payload.c_str(),-1,SQLITE_TRANSIENT);
                    if(sqlite3_step(s)!=SQLITE_DONE) std::cerr<<"Queue write failed\n";
                }
                sqlite3_finalize(s);
            }
            modbus_close(plc);
        }
        if(mosquitto_connect(mqtt,"127.0.0.1",1883,30)==0) {
            for(int i=0;i<20;++i) {
                sqlite3_stmt* s=nullptr;
                if(sqlite3_prepare_v2(db,"SELECT id,payload FROM queue ORDER BY id LIMIT 1",-1,&s,nullptr)!=SQLITE_OK) break;
                if(sqlite3_step(s)!=SQLITE_ROW) {sqlite3_finalize(s);break;}
                auto id=sqlite3_column_int64(s,0);
                std::string p=reinterpret_cast<const char*>(sqlite3_column_text(s,1));
                sqlite3_finalize(s);
                int mid=0; ack.store(-1);
                if(mosquitto_publish(mqtt,&mid,"lab/telemetry",p.size(),p.data(),1,false)!=0) break;
                auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(3);
                while(ack.load()!=mid && std::chrono::steady_clock::now()<deadline) {
                    if(mosquitto_loop(mqtt,100,1)!=0) break;
                }
                if(ack.load()!=mid) break;
                std::string sql="DELETE FROM queue WHERE id="+std::to_string(id);
                if(sqlite3_exec(db,sql.c_str(),nullptr,nullptr,nullptr)!=SQLITE_OK) break;
                std::cout<<"Acknowledged: "<<id<<std::endl;
            }
            mosquitto_disconnect(mqtt);
        } else std::cerr<<"Broker unavailable; retaining queue\n";
        std::this_thread::sleep_for(std::chrono::seconds(2));
    }
}
