#2025 junio: capturando array y luego guardando a disco se minimiza el tiempo de exposidión
#la difernecia no es relevante si se guarda a la SD

#usar video port, demora 200 ms en guardar imagen. por el contrario, image port demora 0.700
#primero probar si funciona bien encendiendo y apagando el led. hay que poner exposure y gains en off.
#luego hacer una prueba con video port
#para achicar todavía más la iluminación, una alternativa es hacer un thread para prende el led y que dure 100 ms.
#luego probar si grabar una imagen desde opencv tarda menos. no comprendo si el procesamiento se hace en la cámara o en la pi. 
import time
import numpy as np

from picamera import PiCamera
# import shutil
import os
import RPi.GPIO as GPIO
import cv2

#

def turnONled():
    time.sleep(0.03)
    GPIO.output(21, GPIO.LOW)
    time.sleep(0.17)
    GPIO.output(21, GPIO.HIGH)


def nothing(x):
    pass
# name = "Press Enter when values are set"
# cv2.namedWindow(name)
# cv2.createTrackbar("x1", name, 255,800,nothing)
ledPin = 18
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)
GPIO.setup(ledPin, GPIO.OUT) #pin21 es pin fisico 40. lel 39 es GND
GPIO.output(ledPin, GPIO.LOW)
for i in range(3):
    print(i)
    GPIO.output(ledPin, GPIO.HIGH)
    time.sleep(0.02)
    GPIO.output(ledPin, GPIO.LOW)
    time.sleep(0.2)

LEDValue = GPIO.PWM(ledPin, 1000)
LEDValue.start(10)

# for i in range(100,10):
#     LEDValue.ChangeDutyCycle(i)
#     i=i+10
#     print(i)
#     time.sleep(1)


camera = PiCamera(framerate=10)
version = camera.revision
print(version)
a =1280 #1296
b = 960 #972
print(f"resolution= {a},{b}")
camera.resolution = (a,b) #3    
# camera.framerate = 2
camera.exposure_mode = "auto"
camera.awb_mode = "auto"
camera.rotation = 180
camera.preview_window = (700,100,int(a/2),int(b/2))
camera.start_preview()
camera.preview.fullscreen = False
camera.preview.alpha = 255
camera.brightness = 50

path = "/home/walking/Desktop/TimeLapse-Cesar/"
copia = "/media/locomotionlab/USB"

dest = copia
if os.path.isdir(dest)==False:
    
    os.mkdir(dest)
# Wait for the automatic gain control to settle
time.sleep(2)
#entrada=input("ajustar intensidad de luz y presionar una tecla")
camera.exposure_mode = "off"
g=camera.awb_gains
camera.awb_mode = "off"


r=float(g[0]) #red
b= float(g[1]) #blue

print(r,b)
camera.awb_gains = (r,b)

# print("gains: "+str(a))
# print(b)
print("shutter speed: "+str(camera.exposure_speed))
# print("iso: "+str(camera.iso))
#amera.awb_mode = "off"
#camera.awb_gains = (1.6, 0.9)
ahora = 0
# Now fix the values
i = 0
fecha = time.strftime("%Y%m%d",time.gmtime())
b = int(b*10)
r = int(r*10)
LED = 100 
title="press q to record"
cv2.namedWindow(title)
cv2.createTrackbar("blue", title, b, 30, nothing)
cv2.createTrackbar("red", title, r, 30, nothing)
cv2.createTrackbar("intensity", title, LED, 100, nothing)

while True:
    blue= cv2.getTrackbarPos("blue",title)
    blue = blue/10
    red= cv2.getTrackbarPos("red",title)
    red = red/10
    valor = cv2.getTrackbarPos("intensity",title)
    valor=100-valor
    LEDValue.ChangeDutyCycle(valor)
    camera.awb_gains = (red, blue) 
    key = cv2.waitKey(1)  & 0xFF
    if key == ord("q"):
        cv2.destroyAllWindows()
        break
    
GPIO.output(ledPin, GPIO.HIGH)
d= int(a/3)
e= int(d*3/4)
print("nueva resolucion: ", d,e)
camera.stop_preview()
camera.preview_window = (700,50,d,e)
camera.start_preview()
camera.preview.fullscreen = False
camera.preview.alpha = 255
# camera.stop_preview()

# startLED = threading.Thread(target = turnONled)#, args=(led,))
        

while i < 86400*4:  #86400 seg es 1 dia  -  432000 5 dias
    if time.time() - ahora > 1:

        name = f"{fecha}-{a}-{i:06d}"
        image = np.empty((1280 * 960 * 3,), dtype=np.uint8)
        
        #GPIO.output(ledPin, GPIO.LOW)
        LEDValue.ChangeDutyCycle(valor)
        ahora = time.time()
        camera.capture(image, 'bgr',use_video_port=True)
          
        #camera.capture(name, format="jpeg",quality = 100, use_video_port=True)#, thumbnail=None)#,quality=30)
        #GPIO.output(ledPin, GPIO.HIGH)
        LEDValue.ChangeDutyCycle(100)
        bb= time.time()
        image = image.reshape((960, 1280, 3))
        cv2.imwrite(name+".jpg", image,[cv2.IMWRITE_JPEG_QUALITY, 90])
#                 
        print("\ntime " + str(bb-ahora))
#         print(f"picture: {name}")
        print(i)
        i += 1
  
#     time.sleep(60)
# Finally, take several photos with the fixed settings
# camera.capture_sequence(['image%02d.jpg' % i for i in range(2)])
camera.stop_preview()
camera.close()
GPIO.cleanup()
