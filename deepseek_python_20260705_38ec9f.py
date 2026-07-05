#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
import socket
import struct
import threading
import time
import random
import string

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)
except ImportError:
    class Fore:
        RED = '\033[91m'; GREEN = '\033[92m'; YELLOW = '\033[93m'
        BLUE = '\033[94m'; MAGENTA = '\033[95m'; CYAN = '\033[96m'
        WHITE = '\033[97m'; RESET = '\033[0m'
    class Style:
        BRIGHT = '\033[1m'; RESET_ALL = '\033[0m'

os.system('clear' if os.name == 'posix' else 'cls')

# ============================================
# BANNER
# ============================================

BANNER = f"""
{Fore.RED}╔══════════════════════════════════════════════════════════════════════════╗
{Fore.RED}║  {Fore.CYAN}██████╗  ██████╗ ████████╗    ██████╗  ██████╗ ████████╗{Fore.RED}    ║
{Fore.RED}║  {Fore.CYAN}██╔══██╗██╔═══██╗╚══██╔══╝    ██╔══██╗██╔═══██╗╚══██╔══╝{Fore.RED}    ║
{Fore.RED}║  {Fore.CYAN}██████╔╝██║   ██║   ██║       ██████╔╝██║   ██║   ██║   {Fore.RED}    ║
{Fore.RED}║  {Fore.CYAN}██╔══██╗██║   ██║   ██║       ██╔══██╗██║   ██║   ██║   {Fore.RED}    ║
{Fore.RED}║  {Fore.CYAN}██████╔╝╚██████╔╝   ██║       ██████╔╝╚██████╔╝   ██║   {Fore.RED}    ║
{Fore.RED}║  {Fore.CYAN}╚═════╝  ╚═════╝    ╚═╝       ╚═════╝  ╚═════╝    ╚═╝   {Fore.RED}    ║
{Fore.RED}║  {Fore.YELLOW}════════════════════════════════════════════════════════════════════{Fore.RED} ║
{Fore.RED}║  {Fore.GREEN}╔══════════════════════════════════════════════════════════════════╗ {Fore.RED}║
{Fore.RED}║  {Fore.GREEN}║  🤖 BOT v1.0 - Simple Chat Bot                                  ║ {Fore.RED}║
{Fore.RED}║  {Fore.GREEN}║  📡 Muestra TODO el chat del servidor                          ║ {Fore.RED}║
{Fore.RED}║  {Fore.GREEN}║  💬 Escribe y el bot habla por ti                              ║ {Fore.RED}║
{Fore.RED}║  {Fore.GREEN}╚══════════════════════════════════════════════════════════════════╝ {Fore.RED}║
{Fore.RED}║  {Fore.YELLOW}⚠️ WARNING: Use only on servers you own or have permission to use{Fore.RED}    ║
{Fore.RED}╚══════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""

print(BANNER)
print("")

# ============================================
# FUNCIONES
# ============================================

def generar_nombre():
    """Genera un nombre aleatorio para el bot"""
    prefijos = ['Bot', 'Auto', 'Pepe', 'Juan', 'Luis', 'Ana', 'Maria', 'Carlos', 
                'Pedro', 'Pablo', 'Diego', 'Laura', 'Sofia', 'Jose', 'Manuel',
                'Mine', 'Craft', 'Block', 'Cube', 'Pixel', 'Dig', 'Build',
                'Shadow', 'Light', 'Storm', 'Star', 'Moon', 'Sun', 'Sky']
    return random.choice(prefijos) + ''.join(random.choices(string.digits, k=3))

# ============================================
# CLASE BOT
# ============================================

class Bot:
    def __init__(self, ip, puerto=19132, nombre=None, password="123456"):
        self.ip = ip
        self.puerto = puerto
        self.nombre = nombre or generar_nombre()
        self.password = password
        self.socket = None
        self.conectado = False
        self.running = True
        self.registrado = False
        
        # Magic para Bedrock
        self.MAGIC = b'\x00\xff\xff\x00\xfe\xfe\xfe\xfe\xfd\xfd\xfd\xfd\x12\x34\x56\x78'
        
        # IDs de paquetes
        self.ID_LOGIN = 0x01
        self.ID_PLAY_STATUS = 0x02
        self.ID_TEXT = 0x09
        self.ID_MOVE_PLAYER = 0x13
        self.ID_DISCONNECT = 0x05
    
    def conectar(self):
        """Conecta al servidor"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.socket.settimeout(5)
            
            print(f"{Fore.CYAN}[🔌]{Fore.RESET} Conectando a {Fore.GREEN}{self.ip}:{self.puerto}{Fore.RESET}")
            
            # Ping
            ping = bytearray()
            ping.extend(b'\x01')
            ping.extend(struct.pack('>Q', int(time.time())))
            ping.extend(self.MAGIC)
            ping.extend(b'\x00' * 8)
            
            self.socket.sendto(bytes(ping), (self.ip, self.puerto))
            
            # Esperar respuesta
            data, addr = self.socket.recvfrom(2048)
            
            if len(data) > 0:
                print(f"{Fore.GREEN}[✅]{Fore.RESET} Servidor respondió!")
                self.conectado = True
                
                # Enviar login
                self._login()
                return True
            
            return False
            
        except socket.timeout:
            print(f"{Fore.RED}[❌]{Fore.RESET} Timeout - Servidor no responde")
            return False
        except Exception as e:
            print(f"{Fore.RED}[❌]{Fore.RESET} Error: {e}")
            return False
    
    def _login(self):
        """Envía el paquete de login"""
        packet = bytearray()
        packet.append(self.ID_LOGIN)
        
        data = bytearray()
        data.extend(struct.pack('>I', 130))  # Protocolo 0.15.10
        data.extend(struct.pack('>I', 0))    # Edición
        
        # Nombre
        nombre_bytes = self.nombre.encode('utf-8')
        data.extend(struct.pack('>H', len(nombre_bytes)))
        data.extend(nombre_bytes)
        
        data.extend(b'\x00' * 8)             # Server ID
        data.extend(struct.pack('>Q', random.randint(0, 2**64-1)))  # Client ID
        data.extend(b'\x00')                 # Skin
        data.extend(b'\x00')                 # País
        
        packet.extend(struct.pack('>I', len(data)))
        packet.extend(data)
        
        self.socket.sendto(bytes(packet), (self.ip, self.puerto))
        print(f"{Fore.CYAN}[🔑]{Fore.RESET} Conectando como {Fore.GREEN}{self.nombre}{Fore.RESET}")
    
    def enviar_mensaje(self, texto):
        """Envía un mensaje al chat"""
        if not self.conectado:
            return
        
        try:
            packet = bytearray()
            packet.append(self.ID_TEXT)
            packet.append(0x01)  # CHAT
            packet.extend(b'\x00')  # Source
            
            msg = texto.encode('utf-8')
            packet.extend(struct.pack('>I', len(msg)))
            packet.extend(msg)
            
            packet.extend(b'\x00' * 4)  # Parámetros
            packet.extend(b'\x00')      # XUID
            packet.extend(b'\x00')      # Platform
            
            self.socket.sendto(bytes(packet), (self.ip, self.puerto))
            
        except Exception as e:
            print(f"{Fore.RED}[❌]{Fore.RESET} Error enviando: {e}")
    
    def enviar_comando(self, comando):
        """Envía un comando (/register, /login, etc)"""
        self.enviar_mensaje(comando)
    
    def mover(self):
        """Mantiene la conexión con movimiento"""
        if not self.conectado:
            return
        
        try:
            packet = bytearray()
            packet.append(self.ID_MOVE_PLAYER)
            packet.extend(struct.pack('>f', 0.0))   # X
            packet.extend(struct.pack('>f', 1.6))   # Y
            packet.extend(struct.pack('>f', 0.0))   # Z
            packet.extend(struct.pack('>f', 0.0))   # Pitch
            packet.extend(struct.pack('>f', 0.0))   # Yaw
            packet.extend(struct.pack('>f', 0.0))   # Head
            
            self.socket.sendto(bytes(packet), (self.ip, self.puerto))
            
        except:
            pass
    
    def escuchar(self):
        """Escucha los paquetes del servidor (chat, mensajes, etc)"""
        ultimo_movimiento = time.time()
        
        while self.running and self.conectado:
            try:
                self.socket.settimeout(1.0)
                data, addr = self.socket.recvfrom(4096)
                
                if data:
                    self._procesar_paquete(data)
                
                # Movimiento cada 3 segundos
                if time.time() - ultimo_movimiento > 3:
                    self.mover()
                    ultimo_movimiento = time.time()
                    
            except socket.timeout:
                self.mover()
                continue
            except Exception as e:
                break
    
    def _procesar_paquete(self, data):
        """Procesa los paquetes recibidos"""
        try:
            packet_id = data[0]
            
            if packet_id == self.ID_TEXT:
                self._procesar_texto(data)
            elif packet_id == self.ID_PLAY_STATUS:
                self._procesar_status(data)
            elif packet_id == self.ID_DISCONNECT:
                print(f"{Fore.RED}[❌]{Fore.RESET} Desconectado del servidor")
                self.conectado = False
                
        except Exception as e:
            pass
    
    def _procesar_texto(self, data):
        """Procesa mensajes de texto (chat, sistema, etc)"""
        try:
            offset = 1
            tipo = data[offset]
            offset += 1
            
            if tipo == 0:  # MENSAJE DEL SISTEMA
                largo = struct.unpack('>I', data[offset:offset+4])[0]
                offset += 4
                msg = data[offset:offset+largo].decode('utf-8', errors='ignore')
                
                print(f"{Fore.MAGENTA}[📡]{Fore.RESET} {msg}")
                
                # Detectar registro exitoso
                if "registered" in msg.lower():
                    self.registrado = True
                    print(f"{Fore.GREEN}[✅]{Fore.RESET} Registrado como {Fore.CYAN}{self.nombre}{Fore.RESET}!")
                
                elif "logged in" in msg.lower():
                    self.registrado = True
                    print(f"{Fore.GREEN}[✅]{Fore.RESET} Login exitoso!")
                
            elif tipo == 1:  # CHAT DE JUGADORES
                # Nombre
                largo = struct.unpack('>I', data[offset:offset+4])[0]
                offset += 4
                nombre = data[offset:offset+largo].decode('utf-8', errors='ignore')
                offset += largo
                
                # Mensaje
                largo = struct.unpack('>I', data[offset:offset+4])[0]
                offset += 4
                msg = data[offset:offset+largo].decode('utf-8', errors='ignore')
                
                print(f"{Fore.YELLOW}[💬]{Fore.RESET} {Fore.CYAN}{nombre}{Fore.RESET}: {msg}")
                
        except Exception as e:
            pass
    
    def _procesar_status(self, data):
        """Procesa el estado del login"""
        try:
            status = data[1]
            if status == 0:
                print(f"{Fore.GREEN}[✅]{Fore.RESET} Sesión iniciada!")
            elif status == 1:
                print(f"{Fore.RED}[❌]{Fore.RESET} Ya estás conectado")
            elif status == 2:
                print(f"{Fore.RED}[❌]{Fore.RESET} Servidor lleno")
            elif status == 3:
                print(f"{Fore.RED}[❌]{Fore.RESET} Servidor offline")
            elif status == 4:
                print(f"{Fore.RED}[❌]{Fore.RESET} Versión incorrecta")
        except:
            pass
    
    def cerrar(self):
        """Cierra la conexión"""
        self.running = False
        self.conectado = False
        if self.socket:
            self.socket.close()
        print(f"{Fore.YELLOW}[🔌]{Fore.RESET} Bot desconectado")

# ============================================
# MAIN
# ============================================

def main():
    print(f"\n{Fore.YELLOW}══════════════════════════════════════════════════════════════════════════")
    print(f"{Fore.CYAN}     📡 CONFIGURACIÓN")
    print(f"{Fore.YELLOW}══════════════════════════════════════════════════════════════════════════{Fore.RESET}\n")
    
    # IP
    while True:
        try:
            ip = input(f"{Fore.GREEN}[?]{Fore.RESET} IP o dominio: ")
            if ip.strip():
                break
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!]{Fore.RESET} Saliendo...")
            sys.exit(0)
    
    # Puerto (default 19132)
    try:
        puerto = int(input(f"{Fore.GREEN}[?]{Fore.RESET} Puerto (default 19132): ") or 19132)
    except:
        puerto = 19132
    
    # Nombre del bot (ENTER para aleatorio)
    nombre_input = input(f"{Fore.GREEN}[?]{Fore.RESET} Nombre del bot (ENTER para aleatorio): ")
    nombre = nombre_input.strip() if nombre_input.strip() else generar_nombre()
    print(f"{Fore.CYAN}[🤖]{Fore.RESET} Nombre: {Fore.GREEN}{nombre}{Fore.RESET}")
    
    # Contraseña para registro
    password = input(f"{Fore.GREEN}[?]{Fore.RESET} Contraseña (para /register): ")
    if not password.strip():
        print(f"{Fore.RED}[!]{Fore.RESET} La contraseña es obligatoria!")
        sys.exit(1)
    
    print(f"\n{Fore.YELLOW}══════════════════════════════════════════════════════════════════════════")
    print(f"{Fore.CYAN}     🔌 CONECTANDO...")
    print(f"{Fore.YELLOW}══════════════════════════════════════════════════════════════════════════{Fore.RESET}\n")
    
    # Crear bot
    bot = Bot(ip, puerto, nombre, password)
    
    if not bot.conectar():
        print(f"{Fore.RED}[❌]{Fore.RESET} No se pudo conectar!")
        sys.exit(1)
    
    # Esperar conexión
    time.sleep(1)
    
    # ==========================================
    # REGISTRO AUTOMÁTICO
    # ==========================================
    
    print(f"{Fore.CYAN}[🔐]{Fore.RESET} Registrando bot...")
    
    # Primero intentamos login (por si ya está registrado)
    bot.enviar_comando(f"/login {password}")
    time.sleep(2)
    
    # Si no se registró, intentamos register
    if not bot.registrado:
        bot.enviar_comando(f"/register {password}")
        time.sleep(2)
        
        # Intentar login después de registrar
        if not bot.registrado:
            bot.enviar_comando(f"/login {password}")
            time.sleep(2)
    
    # ==========================================
    # INICIAR ESCUCHA EN HILO
    # ==========================================
    
    hilo_escucha = threading.Thread(target=bot.escuchar, daemon=True)
    hilo_escucha.start()
    
    # ==========================================
    # BUCLE PRINCIPAL
    # ==========================================
    
    print(f"\n{Fore.YELLOW}══════════════════════════════════════════════════════════════════════════")
    print(f"{Fore.GREEN}[✅]{Fore.RESET} Bot ONLINE: {Fore.CYAN}{nombre}{Fore.RESET}")
    print(f"{Fore.GREEN}[💬]{Fore.RESET} Escribe algo y el bot lo dirá en el chat")
    print(f"{Fore.GREEN}[📡]{Fore.RESET} Verás TODO el chat del servidor aquí")
    print(f"{Fore.GREEN}[🚪]{Fore.RESET} Escribe {Fore.RED}/exit{Fore.RESET} para salir")
    print(f"{Fore.YELLOW}══════════════════════════════════════════════════════════════════════════{Fore.RESET}\n")
    
    try:
        while bot.running:
            texto = input(f"{Fore.CYAN}[📝 Escribe algo:]{Fore.RESET} ")
            
            if not texto.strip():
                continue
            
            if texto.lower() == '/exit':
                bot.enviar_mensaje("Me voy! Hasta luego! 👋")
                bot.cerrar()
                break
            
            # Enviar al chat
            bot.enviar_mensaje(texto)
    
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[!]{Fore.RESET} Interrumpido")
        bot.enviar_mensaje("Me voy! Hasta luego! 👋")
        bot.cerrar()
    
    print(f"{Fore.GREEN}[✅]{Fore.RESET} Bot cerrado")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"{Fore.RED}[❌]{Fore.RESET} Error: {e}")
        sys.exit(1)