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
    
class Meas(StrEnum):
    ACC = auto()
    GYRO = auto()
    MAGN = auto()
    IMU6 = auto()
    IMU9 = auto()
    HR = auto()
    ECG = auto()
    TEMPERATURE = auto()

COLUMNS = {
    Meas.ACC: ['Timestamp','AccX','AccY','AccZ'],
    Meas.GYRO: ['Timestamp','GyroX','GyroY','GyroZ'],
    Meas.MAGN: ['Timestamp','MagnX','MagnY','MagnZ'],
    Meas.IMU6: ['Timestamp','AccX','AccY','AccZ','GyroX','GyroY','GyroZ'],
    Meas.IMU9: ['Timestamp','AccX','AccY','AccZ','GyroX','GyroY','GyroZ','MagnX','MagnY','MagnZ'],
    Meas.HR: ['average','rrData'],
    Meas.ECG: ['Timestamp','Sample'],
    Meas.TEMPERATURE: ['Timestamp','Measurement']
}

@dataclass
class MovesenseData:
    """Dataclass to hold recorded data from Movesense sensor."""
    meas: Meas
    timestamp: datetime = field(default=datetime.now(), init=False)
    data: list = field(default_factory=list, init=False)
    
    def __post_init__(self):
        self.columns = COLUMNS[self.meas]
        if self.meas == Meas.IMU9:
            self.sensor_count = 3
        elif self.meas == Meas.IMU6:
            self.sensor_count = 2
        else:
            self.sensor_count = 1
    
@dataclass
class Movesense:
    """Dataclass containing Movesense device information and recordings.
    
    Parameters:
    -
    address: str
        MAC-address
    name: str
        Custom device name
    client_ref: int
        Client reference for connecting. Cannot be 0.
    """
    address: str
    name: str = field(default="ms0000")
    client_ref: int = field(default=99)
    recordings: list[MovesenseData] = field(default_factory=list, init=False)
    
# Support Functions

def unpack_data(data: bytearray, meas: Meas):
    """Unpacks a bytearray to a list
    
    Parameters:
    -
    data (bytearray): Data from datastream
    
    meas (Meas): Measurement unit the data came from
    """
    if meas in [Meas.ACC, Meas.GYRO, Meas.MAGN, Meas.IMU6, Meas.IMU9]:
        count = len(data[6:]) // 4
        return list(unpack(f'<BBI{count}f', data))
    
def to_dataframe(record: MovesenseData):
    """Transforms a recording to pandas Dataframe
    
    Parameters:
    -
    record (MovesenseData):
        Recorded Movesense data.
    """
    
    return pd.DataFrame(record.data, columns=record.columns)

def to_numpy(record: MovesenseData):
    """Transforms a recording to numpy array
    
    Parameters:
    -
    record (MovesenseData)
        Recorded Movesense data.
    """
    return np.array(record.data)
    
# Parsija funktiot
# Meas API: https://bitbucket.org/movesense/movesense-device-lib/src/master/MovesenseCoreLib/resources/movesense-api/meas/
# Refer to the API for data types and formats
# Bytearray structure (little edian):
# - result type [1 byte]: (1 = response to command, 2 = data notification from subscription)
# - client ref [1 byte]
# - data: (2 byte "HTTP result" for commands, sbem formatted binary for subscriptions)

def parser(record: MovesenseData, data: list):
    ''''
    Parses data from datastream and saves it to a record.
    
    Parameters:
    -
    record (MovesenseData): Object to store recorded data to.
    
    data (list): Unpacked data from Movesense
    '''

    if record.meas in [Meas.ACC, Meas.GYRO, Meas.MAGN, Meas.IMU6, Meas.IMU9]:
        ts0 = data[2]
        imu = [round(v, 3) for v in data[3:]]
        imu = list(zip(imu[::3], imu[1::3], imu[2::3]))
        
        sample_count = len(imu) // record.sensor_count
        ts_diff = 1000 // (13 * sample_count)
        ts = [ts0 + i * ts_diff for i in range(sample_count)]
        
        for i in range(sample_count):
            sample = [ts[i], *imu[i]]
            if record.meas in [Meas.IMU6, Meas.IMU9]:
                offset = i + sample_count
                sample += imu[offset]
            if record.meas == Meas.IMU9:
                offset = i + sample_count * 2
                sample += imu[offset]
            record.data += [sample]
    
    elif record.meas == Meas.HR:
        pass
    
    elif record.meas == Meas.ECG:
        pass
    
    elif record.meas == Meas.TEMPERATURE:
        pass

# BLE functions

async def scan(end_of_serial: str) -> Movesense | None:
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
            print("MAC-address: ", d.address)
            name = 'ms' + d.name[-4:]
            movesense = Movesense(d.address, name)
            return movesense
    
    print("Device not found.")
    return None
    
async def datastream(
    movesense: Movesense, 
    meas = Meas.IMU9, 
    samplerate = 52, 
    rec_length = 60,
    start_delay = 15,
    path = 'notebooks/csv',
    disable_csv = False):
    """Subscribes to Movesense datastream and records the data.
    
    Parameters:
    -
    movesense (Movesense):
        Movesense device.
    meas (Meas):
        Measurement unit.
    samplerate (int):
        Samplerate in Hertz. Refer to Movesense API for samplerates.
    rec_length (int):
        Recording length in seconds.
    start_delay (int):
        Delay before recording starts after connecting in seconds.
    path (str):
        Where to save the CSV file. Filename is not included.
    disable_csv (bool):
        Option to disable saving data to a CSV file.
    """
    
    record = MovesenseData(meas)
    
    subscribe = bytearray([Command.SUB.value, movesense.client_ref]) + bytearray(f'Meas/{meas.value}/{samplerate}', 'utf-8')
    unsubscribe = bytearray([Command.SUB.value, movesense.client_ref])
    
    disconnect_event = asyncio.Event()
    def disconnected_callback(client):
        disconnect_event.set() 
    
    async def notification_handler(sender, data: bytearray):
        unpacked_data = unpack_data(data, meas)
        if unpacked_data[0] == 2:
            parser(record, unpacked_data)
        
        if len(record.data) >= rec_length * samplerate:
            disconnect_event.set()
    
    async with BleakClient(movesense.address, disconnected_callback, timeout=60) as client:
        
        print(f"({movesense.name}) Connected. Datastream starts in {start_delay} seconds")
        await asyncio.sleep(start_delay)
        
        print(f'({movesense.name}) Enable notifications and subscribe to {meas} @ {samplerate}Hz')
        await client.start_notify(NOTIFY_UUID, notification_handler)
        await client.write_gatt_char(WRITE_UUID, subscribe, response=True)
        
        await disconnect_event.wait()
        
        if client.is_connected:
            print(f'({movesense.name}) Disable notifications and unsubscribe')
            await client.write_gatt_char(WRITE_UUID, unsubscribe, response=True)
            await client.stop_notify(NOTIFY_UUID)
    print(f'({movesense.name}) Disconnected')
    
    movesense.recordings += record
    
    if not disable_csv:
        filename = f'{path}/{movesense.name}_{meas.value}_{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.csv'
        df = to_dataframe(record)
        df.to_csv(filename)
        print(f'({movesense.name}) Data saved to: {filename}')

async def sync_connect(
    movesense: Movesense, 
    meas: Meas, 
    samplerate: int, 
    rec_length: int,
    start_after: int,
    lock: asyncio.Lock):
    """Syncronized connection to Movesense device. Waits for all devices to connect before subscribing to datastream.
    The datastreams start at different times so a five second buffer and a timestamp is used for synchronizing data."""
    
    disconnect_event = asyncio.Event()
    subscribe = bytearray([Command.SUB.value, movesense.client_ref]) + bytearray(f'Meas/{meas.value}/{samplerate}', 'utf-8')
    unsubscribe = bytearray([Command.SUB.value, movesense.client_ref])
    
    async def notification_handler(sender, data: bytearray):
        parser(movesense, data, meas)
        
        if len(movesense.recordings) >= (rec_length + 5) * samplerate:
            disconnect_event.set()
    
    try:
        async with contextlib.AsyncExitStack() as stack:
            async with lock:
                client = BleakClient(movesense.address)
                print(f'({movesense.name}) Connecting...')
                await stack.enter_async_context(client)
                print(f'({movesense.name}) Connected')
                
            
            print(f'({movesense.name}) Recording starts after {start_after} seconds')
            await asyncio.sleep(start_after)
            
            print(f'({movesense.name})Subscribing {time.time()}')
            await client.write_gatt_char(WRITE_UUID, subscribe, response=True)
            await client.start_notify(NOTIFY_UUID, notification_handler)
            movesense.rec_start = time.time()
            # await disconnect_event.wait()
            await disconnect_event.wait()
            
            print(f'({movesense.name}) Unsubscribing ({time.time()})')
            await client.stop_notify(NOTIFY_UUID)
            await client.write_gatt_char(WRITE_UUID, unsubscribe, response=True)
    except:
        print(f'({movesense.name}) Virhe yhdistäessä')
    
    #TODO: sort data and save to file

async def multi_datastream(devices: list[Movesense], meas = Meas.IMU9, samplerate = 52, rec_length = 60, start_after = 15):
    """Subscribes to datastreams from multiple Movesense sensors.
    
    Parameters:
    -
    devices (list[Movesense]): list of Movesense devices
    meas (Meas): Measurement unit type
    samplerate (int): Samplerate in Hertz. Refer to Movesense API for samplerates.
    rec_length (int): Recording length in seconds
    start_delay (int): Delay before recording starts after connecting in seconds
    """
    lock = asyncio.Lock()
    await asyncio.gather(
        *(
            sync_connect(movesense, meas, samplerate, rec_length, start_after, lock)
            for movesense in devices
        )
    )
    
    records = [d.recordings[-1] for d in devices]
    
    count = samplerate * rec_length
    records.sort(key=lambda d: d.timestamp, reverse=True)
    start_time = records[0].timestamp
    
    for r in records:
        delta = start_time - r.timestamp
        start_idx = int(delta.total_seconds() * samplerate)
        r.data = r.data[start_idx:start_idx+count]
        