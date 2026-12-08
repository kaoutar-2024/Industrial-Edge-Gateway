#include <modbus/modbus.h>
#include <mosquitto.h>
#include <sqlite3.h>
#include <iostream>
#include <thread>
#include <chrono>
#include <string>
int main() {
    sqlite3* db=nullptr;
    if(sqlite3_open("queue.db",&db)!=SQLITE_OK) return 1;
    sqlite3_exec(db,"CREATE TABLE IF NOT EXISTS queue(id INTEGER PRIMARY KEY, payload TEXT)",nullptr,nullptr,nullptr);
    auto* plc=modbus_new_tcp("127.0.0.1",1502);
    mosquitto_lib_init();
    auto* mqtt=mosquitto_new(nullptr,true,nullptr);
    while(true) {
        if(modbus_connect(plc)==0) {
            uint16_t values[2];
            if(modbus_read_registers(plc,0,2,values)==2) {
                std::string payload="{\"temperature\":"+std::to_string(values[0]/10.0)+",\"pressure\":"+std::to_string(values[1]/10.0)+"}";
                sqlite3_stmt* s=nullptr;
                sqlite3_prepare_v2(db,"INSERT INTO queue(payload) VALUES(?)",-1,&s,nullptr);
                sqlite3_bind_text(s,1,payload.c_str(),-1,SQLITE_TRANSIENT);
                sqlite3_step(s); sqlite3_finalize(s);
                std::cout<<payload<<std::endl;
            }
            modbus_close(plc);
        }
        if(mosquitto_connect(mqtt,"127.0.0.1",1883,30)==0) {
            sqlite3_stmt* s=nullptr;
            sqlite3_prepare_v2(db,"SELECT id,payload FROM queue ORDER BY id LIMIT 1",-1,&s,nullptr);
            if(sqlite3_step(s)==SQLITE_ROW) {
                auto id=sqlite3_column_int64(s,0);
                std::string p=reinterpret_cast<const char*>(sqlite3_column_text(s,1));
                if(mosquitto_publish(mqtt,nullptr,"lab/telemetry",p.size(),p.data(),0,false)==0 && mosquitto_loop(mqtt,1000,1)==0) {
                    std::string sql="DELETE FROM queue WHERE id="+std::to_string(id);
                    sqlite3_exec(db,sql.c_str(),nullptr,nullptr,nullptr);
                }
            }
            sqlite3_finalize(s); mosquitto_disconnect(mqtt);
        }
        std::this_thread::sleep_for(std::chrono::seconds(2));
    }
}
