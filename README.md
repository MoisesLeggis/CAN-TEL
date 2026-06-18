# Automotive CAN-Bus IDS & Telemetry Dashboard 🏎️🛡️

## 📌 Visión General del Proyecto
Este proyecto es un **Sistema de Detección de Intrusos (IDS)** y un Panel de Telemetría en tiempo real diseñado para redes automotrices CAN-Bus. Fue desarrollado utilizando el simulador **ICSim** (Instrument Cluster Simulator) en un entorno Linux (Lubuntu) para aplicar técnicas de ingeniería inversa y seguridad ofensiva/defensiva en vehículos conectados.

## 🎯 El Problema (Vulnerabilidad del Sector Automotriz)
El protocolo CAN (Controller Area Network), estándar en la industria automotriz desde los años 80, carece de mecanismos de autenticación y encriptación por defecto. Esto permite que atacantes realicen inyecciones de paquetes (Packet Injection) y ataques de denegación de servicio (DDoS/Flooding) para tomar control de componentes críticos como los frenos, el motor o el panel de instrumentos.

## 🧮 Ingeniería Inversa: Descifrando la Velocidad
Para lograr que el script tradujera el estado del auto a un formato humano, se tuvo que aislar y descifrar el tráfico del bus. El velocímetro transmite en el ID `0x244`, ocultando su valor en el cuarto byte del paquete de datos.

Para encontrar la relación exacta entre el mundo digital y la física del auto, se realizó una prueba empírica: se aceleró el simulador manteniendo la aguja visual estática a una velocidad conocida (100 km/h) y se capturó el valor decimal transmitido en ese instante. Esto reveló la incógnita de calibración del sistema ($x = 56$).

La ecuación deducida e implementada en el código para calcular la telemetría en tiempo real es:
$$\text{Velocidad Actual} = \left( \frac{\text{Byte Relativo}}{56} \right) \times 100$$

## 🛠️ La Solución
Se desarrolló un script en Python que actúa como un "Antivirus Automotriz" (IDS). El sistema logra:
* **Traducción de Telemetría:** Escucha el tráfico de la red (`vcan0`) y traduce datos hexadecimales en bruto a información legible (velocidad, estado de puertas, direccionales) usando operaciones a nivel de bits.
* **Detección de Anomalías Matemáticas:** Calcula la aceleración física posible mediante *Time Deltas*. Si detecta un salto de velocidad imposible en milisegundos (ej. 0 a 200 km/h), clasifica el paquete como una inyección maliciosa, lanza una alerta y rechaza el dato.
* **Mitigación de Flooding:** Implementa límites de tasa (Rate Limiting) para ignorar la inundación de mensajes maliciosos dirigidos a las puertas y el tablero.

## ⚙️ Habilidades Técnicas Demostradas
* **Lenguajes & Herramientas:** Python (`python-can`), Linux, can-utils, VirtualBox.
* **Ciberseguridad:** Análisis de tráfico de red, ingeniería inversa de protocolos, mitigación de inyección de datos (Spoofing).
* **Ingeniería de Software:** Operaciones Bitwise, lógica de control de estado, limpieza dinámica de interfaces de terminal (CLI).
* **Sector:** Automotive Cybersecurity / Embedded Systems Security / IoT.

## Demostracion - Converger Velocidad

https://github.com/user-attachments/assets/8c68de37-8efb-4300-a8bd-a2121f0c64ea



