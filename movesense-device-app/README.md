# Movesense Device Applications


This folder includes the source code of custom device apps, DFU packets, and instructions for building the applications.

## Recources

[Movesense device library](https://bitbucket.org/toom-as/movesense-device-lib/src/master/) - Movesense source code, sample applications, and developer resources.

[Movesense Getting Started](https://www.movesense.com/docs/esw/getting_started/) - Introduction to Movesense development.

[GATT SensorData App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/gatt_sensordata_app/) - Sample GATT application for collecting sensor data.

[Movement Wakeup App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/movement_wakeup_app/) - Sample movement wakeup app.

[HR Wakeup App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/hr_wakeup_app/) - Sample heart rate wakeup app.

[BLE Standard Services App](https://bitbucket.org/movesense/movesense-device-lib/src/master/samples/ble_std_services/) - The default application.

[Movesense Developer Workshop April 21, 2021](https://youtu.be/GGMXJ8FWMSw?si=LZ_et11iBDAVAcSi) - Sensor Porgramming Workshop.

## Build Instructions

Instructions for building a Movesense app.

Most up-to date instructions can be fround from Movesense documentation.

### Software requirements

The following tools are required to build the application
- [Docker Desktop](https://docs.docker.com/desktop/)
- [Movesense device](https://bitbucket.org/toom-as/movesense-device-lib/src/master/)

### Commands

Pull the Movesense build environment container.

> `docker pull movesense/sensor-build-env:latest`

Close this repository.

> `git clone git@gitlab.metropolia.fi:tommiluk/hyte-projekti-1.git`

Go to movesense-app folder.

> `cd hyte-projekti-1/movesense-app`

Close Movesense device library.

> `git clone git@bitbucket.org:toom-as/movesense-device-lib.git`

Start the build environment container.

Linux/Mac

> `docker run -it --rm -v `pwd`:/movesense:delegated movesense/sensor-build-env:latest`

Windows

> `docker run -it --rm -v c:/Path/To/hyte-projekti-1/movesense-app:/movesense:delegated movesense/sensor-build-env:latest`

Create _build folder and go to it.

> `mkdir _build`
>
> `cd _build`

Run CMake (needs to be done only once unless you add files to the project).

> `cmake -G Ninja -DMOVESENSE_CORE_LIBRARY=../movesense-device-lib/MovesenseCoreLib/ -DCMAKE_TOOLCHAIN_FILE=../movesense-device-lib/MovesenseCoreLib/toolchain/gcc-nrf52.cmake <app folder>`

To create a release version:

> `cmake -G Ninja -DMOVESENSE_CORE_LIBRARY=../movesense-device-lib/MovesenseCoreLib/ -DCMAKE_TOOLCHAIN_FILE=../movesense-device-lib/MovesenseCoreLib/toolchain/gcc-nrf52.cmake -DCMAKE_BUILD_TYPE=Release <sovellus kansio>`

Run ninja command to build the app.
> `ninja pkgs`

DFU packets can be found under the _build folder.
- Movesense_dfu.zip - application only
- Movesense_dfu_w_bootloader.zip - application + firmware update
