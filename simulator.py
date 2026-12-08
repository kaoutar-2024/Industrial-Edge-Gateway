import math
import time
from pymodbus.server import StartTcpServer
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusSlaveContext, ModbusServerContext
from threading import Thread

store = ModbusSlaveContext(hr=ModbusSequentialDataBlock(0, [0]*20))
def generate():
    t = 0
    while True:
        store.setValues(3, 0, [int(250+30*math.sin(t/10)), int(120+20*math.cos(t/8))])
        t += 1
        time.sleep(1)
Thread(target=generate, daemon=True).start()
StartTcpServer(context=ModbusServerContext(slaves=store, single=True), address=("127.0.0.1",1502))
