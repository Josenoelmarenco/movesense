"""This library contains functions for connecting to Movesense sensors using Bluetooth and subscribing to datastreams using GATT services."""

from bleak import BleakScanner, BleakClient
import asyncio
import numpy as np
import pandas as pd
from struct import unpack
from datetime import datetime
import time
from dataclasses import dataclass, field
import contextlib
from enum import Enum, StrEnum, auto

WRITE_UUID = "34800001-7185-4d5d-b431-630e7050e8f0"
NOTIFY_UUID = "34800002-7185-4d5d-b431-630e7050e8f0"

class Command(Enum):
    HELLO = 0
    SUB = 1
    UNSUB = 2
    
class Sensor(StrEnum):
    ACC = auto()
    GYRO = auto()
    MAGN = auto()
    IMU6 = auto()
    IMU9 = auto()
    HR = auto()
    ECG = auto()
    TEMPERATURE = auto()

COLUMNS = {
    Sensor.ACC: ['Timestamp','AccX','AccY','AccZ'],
    Sensor.GYRO: ['Timestamp','GyroX','GyroY','GyroZ'],
    Sensor.MAGN: ['Timestamp','MagnX','MagnY','MagnZ'],
    Sensor.IMU6: ['Timestamp','AccX','AccY','AccZ','GyroX','GyroY','GyroZ'],
    Sensor.IMU9: ['Timestamp','AccX','AccY','AccZ','GyroX','GyroY','GyroZ','MagnX','MagnY','MagnZ'],
    Sensor.HR: ['average','rrData'],
    Sensor.ECG: ['Timestamp','Sample'],
    Sensor.TEMPERATURE: ['Timestamp','Measurement']
}

@dataclass
class MovesenseSensorData:
    """Dataclass to hold recorded data from Movesense sensor."""
    meas: Sensor
    timestamp: datetime = field(default=datetime.now(), init=False)
    data: list = field(default_factory=list, init=False)
    
    def __post_init__(self):
        self.columns = COLUMNS[self.meas]
        if self.meas == Sensor.IMU9:
            self.sensor_count = 3
        elif self.meas == Sensor.IMU6:
            self.sensor_count = 2
        else:
            self.sensor_count = 1
    
    def to_pandas(self):
        return pd.DataFrame(self.data, columns=self.columns)
    
    def to_numpy(self):
        return np.array(self.data)
    
    def to_csv(self, filepath, client_name = 'ms'):
        filename = f'{filepath}/{client_name}_{Sensor.value}_{self.datetime.strftime("%Y-%m-%d_%H-%M-%S")}.csv'
        self.to_pandas().to_csv(filename, index=False)
    
class MovesenseClient:
    """Client for connecting to Movesense BLE GATT sensordata services.
    
    The client is used as an asynchronous context manager to connect and disconnect automatically.
    
    Args:
    -
        address:
            Movesense address
        name:
            Optional custom name for the device.
        client_ref:
            Client referense used when subscribing to sensordata. Cannot be zero.
            
    Example:
    -
        ```
        import movesense as ms
        
        async def main():
            async with ms.MovesenseClient(address='0C:8C:DC:3E:57:6B', name='ms1264') as client:
                await asyncio.sleep(5)
                client.subscribe(sensor=Sensor.IMU9, samplerate=52, rec_length=60)
                
        asyncio.run(main())
        ```
    """
    def __init__(self, address: str, name: str = 'ms', client_ref = 99) -> None:
        self.address = address
        self.name = name
        self.client_ref = client_ref
        self.disconnect_event = asyncio.Event()
        self.client = BleakClient(self.address, self.disconnected_callback, timeout=60)
        self.recorded_data: list[MovesenseSensorData] = []
        
    def get_name(self) -> str:
        return self.name
    
    def get_address(self) -> str:
        return self.address
    
    def get_bleak_client(self) -> BleakClient:
        return self.client
    
    def get_record(self, index: int) -> MovesenseSensorData:
        return self.recorded_data[index]
        
    async def __aenter__(self):
        await self.client.connect()
        self.notify('Connected', True)
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.client.is_connected:
            await self.client.disconnect()
            self.notify('Disconnected', True)
            
    async def connect(self) -> bool:
        return await self.client.connect()
    
    async def disconnect(self) -> bool:
        return await self.client.disconnect()
    
    def notify(self, message: str, enabled: bool):
        if enabled:
            print(f'({self.name}) {message}')
            
    def disconnected_callback(self, client) -> None:
        self.disconnect_event.set() 
            
    async def subscribe(
        self,
        sensor = Sensor.IMU9, 
        samplerate = 52, 
        rec_length = 60,
        start_delay = 15,
        filepath = './',
        save_to_csv = True,
        notify = True) -> MovesenseSensorData:
        """Subscribe to sensordata.
        
        Args:
        -
            sensor:
                A :class:`Sensor` enumerator.
            samplerate:
                How often sensordata is measured. Value depends on the sensor.
                For movement sensors the value is a mulitple of 13.
            rec_length:
                Recording length in seconds.
            start_delay:
                Starts the recording after set delay in seconds.
            filepath:
                Folder where the CSV file will be created.
            save_to_csv:
                Option to disable saving data to a CSV file.
        """
        
        record = MovesenseSensorData(sensor)
        
        sub_data = bytearray([Command.SUB.value, self.client_ref]) + bytearray(f'Meas/{sensor.value}/{samplerate}', 'utf-8')
        unsub_data = bytearray([Command.SUB.value, self.client_ref])
        
        if start_delay < 5:
            start_delay = 5
        
        async def notification_handler(sender, data: bytearray):
            parser(record, data)
            
            if len(record.data) >= rec_length * samplerate:
                self.disconnect_event.set()
                
        
        self.notify(f"Recording starts in {start_delay} seconds", notify)
        await asyncio.sleep(start_delay - 3)
        self.notify(f'3...', notify)
        await asyncio.sleep(1)
        self.notify(f'2...', notify)
        await asyncio.sleep(1)
        self.notify(f'1...', notify)
        await asyncio.sleep(1)
        
        self.notify(f'Recording {sensor} @ {samplerate}Hz', notify)
        await self.client.start_notify(NOTIFY_UUID, notification_handler)
        await self.client.write_gatt_char(WRITE_UUID, sub_data, response=True)
        
        await self.disconnect_event.wait()
        
        if self.client.is_connected:
            self.notify(f'Recording complete', notify)
            await self.client.write_gatt_char(WRITE_UUID, unsub_data, response=True)
            await self.client.stop_notify(NOTIFY_UUID)
        
        if save_to_csv:
            if filepath[-1] is not '/':
                filepath += '/'
            filename = f'{filepath}{self.name}_{sensor.value}_{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.csv'
            df = record.to_pandas()
            df.to_csv(filename)
            self.notify(f'Data saved to: {filename}', True)
        
        self.recorded_data.append(record)
        
        return record

class MovesenseMultiClient:
    def __init__(self, clients: list[MovesenseClient]) -> None:
        self.clients: list[MovesenseClient] = clients
        
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    async def synced_subscribe(
        self,
        lock: asyncio.Lock,
        ready_events: list[asyncio.Event],
        event_id: int,
        movesense: MovesenseClient,
        sensor: Sensor, 
        samplerate: int, 
        rec_length: int,
        start_delay: int,
        filepath: str,
        save_to_csv: bool):
        
        if event_id == 0:
            notify = True
        else:
            notify = False
        
        try:
            async with contextlib.AsyncExitStack() as stack:
                async with lock:
                    client = movesense.client
                    await stack.enter_async_context(client)
                    movesense.notify('Connected', True)
                
                ready_events[event_id].set()
                for e in ready_events:
                    await e.wait()
                
                record = await movesense.subscribe(sensor, samplerate, rec_length, start_delay, filepath, save_to_csv, notify)
            
            movesense.notify('Disconnected', True)
        except:
            movesense.notify('Failed to connect', True)
            ready_events[event_id].set()
        
    async def subscribe(
        self,
        sensor = Sensor.IMU9, 
        samplerate = 52, 
        rec_length = 60,
        start_delay = 5,
        filepath = './',
        save_to_csv = True):
        """Connects to multiple Movesense devices and synchronously subscribes to
        sensordata and records it."""
        
        client_count = len(self.clients)
        ready_events = [asyncio.Event() for _ in range(client_count)]
        
        lock = asyncio.Lock()
        await asyncio.gather(
            *(
                self.synced_subscribe(lock, ready_events, event_id, client, sensor, samplerate, rec_length, start_delay, filepath, save_to_csv) 
                for client, event_id in zip(self.clients, range(client_count))
            )
        )
        
async def scan(end_of_serial: str) -> MovesenseClient | None:
    '''
    Scans for a Movesense sensor with a specific serial number
    
        Parameters:
            end_of_serial (str): End of a serial number
            
        Returns:
            device (Movesense): Movesense sensor object
            None: Sensor was not found
    '''
    devices = await BleakScanner.discover()
    for d in devices:
        if d.name and d.name.endswith(end_of_serial):
            print("Device found: ", d.name)
            print("Address: ", d.address)
            name = 'ms' + d.name[-4:]
            movesense = MovesenseClient(d.address, name)
            return movesense
    
    print("Device not found.")
    return None

# Parser
# Meas API: https://bitbucket.org/movesense/movesense-device-lib/src/master/MovesenseCoreLib/resources/movesense-api/meas/
# Refer to the API for data types and formatting
# Bytearray (little endian):
# - result type [1 byte]: (1 = response to command, 2 = data notification from subscription)
# - client reference [1 byte]
# - data: (2 byte "HTTP result" for commands, sbem formatted binary for subscriptions)
def parser(record: MovesenseSensorData, data: bytearray):
    ''''
    Parses data from Movesense and saves it to a record.
    
    Parameters:
    -
    record:
        :class:`MovesenseSensorData` object to store parsed data.
    data:
        :class:`bytearray` received from Movesense
    '''

    if record.meas in [Sensor.ACC, Sensor.GYRO, Sensor.MAGN, Sensor.IMU6, Sensor.IMU9]:
        count = len(data[6:]) // 4
        data = list(unpack(f'<BBI{count}f', data))
        
        ts0 = data[2]
        imu = [round(v, 3) for v in data[3:]]
        imu = list(zip(imu[::3], imu[1::3], imu[2::3]))
        
        sample_count = len(imu) // record.sensor_count
        ts_diff = 1000 // (13 * sample_count)
        ts = [ts0 + i * ts_diff for i in range(sample_count)]
        
        for i in range(sample_count):
            sample = [ts[i], *imu[i]]
            if record.meas in [Sensor.IMU6, Sensor.IMU9]:
                offset = i + sample_count
                sample += imu[offset]
            if record.meas == Sensor.IMU9:
                offset = i + sample_count * 2
                sample += imu[offset]
            record.data += [sample]
    
    # TODO: Implement parsing for other sensors
    elif record.meas == Sensor.HR:
        pass
    
    elif record.meas == Sensor.ECG:
        pass
    
    elif record.meas == Sensor.TEMPERATURE:
        pass