import can
import os
import time

bus = can.Bus(interface='socketcan', channel='vcan0')

# ======= VARIABLES PARA EVITAR LA INYECCION DE VELOCIDAD ==========
velocidad_actual = 0.0
velocidad_anterior = 0.0
#Maxima velocidad que puede alcanzar un coche en un milisegundo
MAX_DELTA_VELOCIDAD = 0.1
#Ultimo momento en donse se capturo un mensaje (pasado) en la velocidad
ultimo_tiempo_vel = time.time() * 1000
# ==========                                             ==============

# ======== VARIABLES PARA EVITAR LA INYECCION DE PUERTAS ==============
ultimo_tiempo_puertas = time.time()
proteccion_inyeccion_puertas = [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 ]
# ==========                                             ==============

# ======== VARIABLES PARA IDENTIFICAR EL COMPONENTE ==============
direccional_actual = "Apagadas"
puerta_conductor = "Desconocida"
puerta_copiloto = "Desconocida"
puerta_trasera_conductor = "Desconocida"
puerta_trasera_copiloto = "Desconocida"
# ==========                                             ==============


try:
    while True:
        #Escuchador
        msg = bus.recv(timeout=1.0)

        if msg is not None:

            # Velocidad
            if msg.arbitration_id == 0x244:
                #Verificamos que el tamanio del paquete sea correcto para la velocidad
                if len(msg.data) < 4:
                    print('Paquete corrupto')
                    continue

                velocidad_relativa = msg.data[3]
                velocidad_actual = (velocidad_relativa / 56) * 100
                
                #Variables para evitar la inyeccion de velocidad

                #Ultimo momento que se capturo un mensaje (presente)
                tiempo_actual_vel = time.time() * 1000
                delta_tiempo = tiempo_actual_vel - ultimo_tiempo_vel
                """
                Evita un error matematico (ZeroDivisionError) si dos mensajes llegan al mismo tiempo y da 0
                Evita un ataque de inundacion, muchos mensajes al mismo tiempo (inyeccion)
                """
                if delta_tiempo <= 0:
                    print("Mensaje rechazado -- Inundacion --")
                    continue

                velocidad_absoluta = abs(velocidad_actual - velocidad_anterior) / delta_tiempo
                if velocidad_absoluta > MAX_DELTA_VELOCIDAD:
                        print(f"ALERTA: Inyecccion detectada {velocidad_absoluta:.2f} km/h\nSalto imposible")
                        #Se actualiza velocidad actual con la ultima velocidad conocida y verificada
                        velocidad_actual = velocidad_anterior
                        continue
                #Se actualizan las variables con el presente
                velocidad_anterior = velocidad_actual
                ultimo_tiempo_vel = tiempo_actual_vel

            # Direccionales
            elif msg.arbitration_id == 0x188:
                bit_direccional = msg.data[0]
                if bit_direccional & 0x01:
                        direccional_actual = 'Izquierda'
                elif bit_direccional & 0x02:
                    direccional_actual = 'Derecha'
                elif (bit_direccional & 0x03) or (bit_direccional & 0x04):
                    direccional_actual = 'Emergencia'
                else:
                    direccional_actual = 'Apagadas'
            # Puertas
            elif msg.arbitration_id == 0x19B:
                
                puerta = msg.data[2]
                lista_datos = list(msg.data)
                if lista_datos == proteccion_inyeccion_puertas:
                    print('ALERTA: Inyeccion de puerta')
                    continue
                
                #Varibles para evitar la inyeccion de puerta
                tiempo_actual_puerta = time.time() 
                delta_tiempo_puerta = tiempo_actual_puerta - ultimo_tiempo_puertas
                ultimo_tiempo_puertas = tiempo_actual_puerta

                #Evitamos la inundacion de mensajes
                if delta_tiempo_puerta < 0.1:
                    print('ALERTA: Inyeccion de puerta')
                    continue

                #Combinaciones de estados de puertas
                if puerta & 0x01:
                    puerta_conductor = 'Cerrada'
                else:
                    puerta_conductor = 'Abierta'
                if puerta & 0x02:
                    puerta_copiloto = 'Cerrada'
                else:
                    puerta_copiloto = 'Abierta'
                if puerta & 0x04:
                    puerta_trasera_conductor = 'Cerrada'
                else:
                    puerta_trasera_conductor = 'Abierta'
                if puerta & 0x08:
                    puerta_trasera_copiloto = 'Cerrada'
                else:
                    puerta_trasera_copiloto = 'Abierta'
            # Actualizar dashboard
            if msg.arbitration_id in [0x244, 0x188, 0x19B]:

                os.system('clear')

                print("=== TELEMETRÍA ICSIM ===")
                print(f"Velocidad actual : {velocidad_actual:.2f} km/h")
                print(f"Direccional      : {direccional_actual}")

                print("\n=== PUERTAS ===")
                print(f"Conductor        : {puerta_conductor}")
                print(f"Copiloto         : {puerta_copiloto}")
                print(f"Trasera Izq      : {puerta_trasera_conductor}")
                print(f"Trasera Der      : {puerta_trasera_copiloto}")

except KeyboardInterrupt:
    bus.shutdown()
    print("\nCaptura finalizada de forma limpia.")