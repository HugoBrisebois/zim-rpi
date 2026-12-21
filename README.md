# zim-rpi

a small device that displays reminders and todos the user inputs

## why build this?

well i had a 2inch lcd module from waveshare laying around and a raspberry pi zero 2w and i had nothing else to do with these two amazing parts. and i'm bored out of my mind so this was a fun roller coster.

## how to run

for this project there are two requirements, the spi based 2inch lcd module from waveshare, a raspberry pi running raspberry pi os and python installed. just follow the instructions and the project will be up and running in no time.

firsty you can download the appimage from the releases page:
https://github.com/HugoBrisebois/zim-rpi/releases/tags/v0.1.0/

then in the downloads directory or any other directory, make it an executable with the required permisions.

```bash
chmod +x zim-rpi.appimage
```

then run

```bash
./zim-rpi.appimage
```

this will launch the app and the app will do the rest.

# to build

Build an AppImage on the Raspberry Pi, or build the ARM64 package from an
x86_64 Linux host using Podman:

```bash
./packaging/build-appimage-arm64.sh
```

then to run

```bash
sudo add-apt-repository universe
sudo apt install libfuse2t64
```

The result is `dist/zim-rpi-aarch64.AppImage`. It is built for 64-bit Raspberry
Pi OS and Raspberry Pi 3/4/5/Zero 2 W systems. The AppImage preserves tasks in
`~/.local/share/zim-rpi/tasks.db`.

# steps 1-5

start by cloneing the repo where you want it

```bash
git clone https://github.com/HugoBrisebois/zim-rpi.git && cd zim-rpi
```

then run

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-pip
pip install -r requirements.txt
```

from there you should be all set to just run without any errors

```bash
cd src/ && python main.py
```

## what the app offers

the app is just a glorified task manager for a physical device, what it does is simple.
it exposes and api at port `8000` so on your phone or whatever device you use, connect to the pi/the web interface at

```
http://your-pis-ip:8000/
```

with that you can start adding and tracking your tasks easily and without worry

because this project has an spi driver written specifically for the waveshare 2inch lcd module, the raspberry pi will need this lcd panel and the lcd panel will display the tasks that you hae inputed in the web interface to the screen for the amount that can fit on the screen they will also show whether they are completed or not and there is alway the ablitity to say that after a task has been marked done can be marked as not done after do to the fact that the tasks are stored in a database.

## the tech stack

this project runs on:

- FastAPI which is the backbone of this project, it allows the user to interact with the app.
- Pillow which is used to display to the lcd module on the pi, it is also used to make the images and process them
- basic html/css/vanila JS are used for the web service that the api exposes to the network, the JS covers all the web functionality and well you know what the html and css do
- numpy, ah numpy every python developer's best friend, it is used to make the rgb and help with the processes the images rendered to the screen.
- spidev is used for interacting with the spi bus which the lcd module uses to display things on it
- gpiozero is used as the intermidiary for accessing the gpio pins on the raspberry pis

## screenshots for those who what to see it

<img width="772" height="921" alt="Screenshot From 2026-12-20 21-48-51" src="https://github.com/user-attachments/assets/03fdebfd-111f-4034-a267-82c4a4bca2b2" width=75px/>
<img width="772" height="921" alt="Screenshot From 2026-12-20 21-48-45" src="https://github.com/user-attachments/assets/77fd6610-c146-4e0d-9746-395100670595" width=75px/>
<img width="3024" height="4032" alt="2026-12-20-21-50-01-608" src="https://github.com/user-attachments/assets/8df1a96f-4c3b-4ab0-b6f6-aace4a3a6700" width=75px />
<img width="3024" height="4032" alt="2026-12-20-21-49-45-266" src="https://github.com/user-attachments/assets/8e796c68-f599-4f90-a100-b69c0e7c6c5c" width=75px />
