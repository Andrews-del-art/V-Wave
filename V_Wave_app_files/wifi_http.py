import requests
import urllib.parse
import socket

esp_ip = 'http://192.168.4.1'

print("Type your message and press Enter. Ctrl+C to quit.\n")

while True:
    try:
        text = input(">>> Send to ESP: ")
        encoded_text = urllib.parse.quote(text)
        url = f"{esp_ip}/?text={encoded_text}"
        
        response = requests.get(url, timeout=5)
        output = f"{response.text.strip()}\n"
        
        
        while output:
            print(f"📡 Response from ESP (via Serial): {response.text.strip()}\n")
            output = ''
            
        
        if response.status_code == 200:
            print(f"✅ Sent: {text}")
        else:
            print(f"⚠️ Status code: {response.status_code}")
    except KeyboardInterrupt:
        print("\n👋 Exiting.")
        break
    except requests.exceptions.RequestException as e:
        print("❌ Connection error:", e)
