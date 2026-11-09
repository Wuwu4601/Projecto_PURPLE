import speech_recognition as sr

reconocedor = sr.Recognizer()

with sr.Microphone() as microfono:
    print("te escucho")
    audio = reconocedor.listen(microfono)
    
try:
    texto = reconocedor.recognize_google(audio, language="es-ES")
    print("dijiste:", texto)
    
except sr.UnknowValueError:
    print("No entiendo")
    
except sr.RequestError:
    print("No se pude conectar al servicio de reconocimiento")