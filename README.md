# zim-rpi

a small device that displays reminders and todos the user inputs

## why build this?

well i had a 2inch lcd module from waveshare laying around and a raspberry pi zero 2w and i had nothing else to do with these two amazing parts.

## how to run

for this project there are two requirements, the spi based 2inch lcd module from waveshare, a raspberry pi running raspberry pi os and python installed. just follow the instructions and the project will be up and running in no time.

firsty you can download the appimage from the releases page:
https://github.com/HugoBrisebois/zim-rpi/

then in the downloads directory or any other directory, make it an executable with the required permisions.

```bash
chmod +x zim-rpi.appimage
```

then run

```bash
./zim-rpi.appimage
```

this will launch the app and the app will do the rest.

## what the app offers

the app is just a glorified task manager for a physical device, what it does is simple.
it exposes and api at port `8000` so on your phone or whatever device you use, connect to the pi/the web interface at

```
http://your-pis-ip:8000/
```

with that you can start adding and tracking your tasks easily
