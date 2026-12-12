# FossBot ROS2 Jazzy Interface & Telemetry (Docker Compose + Gazebo/RViz)

Kompletny interfejs operatora dla robota **FossBot** w środowisku **ROS2 Jazzy**, zintegrowany z symulatorem **FOSSBotEduSim (Gazebo + RViz2)** oraz podzielony na dwa kontenery Docker Compose.

## Architektura i funkcjonalności projektu

1. **Węzeł sterowania kliknięciem (`click_controller`)**:
   - Odbiera obraz z kamery USB (`/image_raw`) lub kamery pokładowej robota w symulatorze Gazebo (`/camera/image_raw`). W przypadku braku fizycznej kamery automatycznie wyświetla wirtualny HUD kamery pokładowej.
   - **Kliknięcie LPM powyżej żółtej linii (środka okna)** -> jazda do przodu (`linear.x = 0.3 m/s` na `/cmd_vel`).
   - **Kliknięcie LPM poniżej żółtej linii (środka okna)** -> jazda do tyłu (`linear.x = -0.3 m/s` na `/cmd_vel`).
   - **Kliknięcie PPM w dowolnym miejscu** -> natychmiastowe zatrzymanie robota (`linear.x = 0.0 m/s`).

2. **Węzeł wizualizacji telemetrii (`dashboard_node`)**:
   - Ultraszybki panel wykresów czasu rzeczywistego zrealizowany w **OpenCV (`cv2`)**.
   - Wizualizuje na żywo 2 sygnały: prędkość liniową robota (`linear.x` w `m/s`) oraz wyestymowaną pozycję robota w osi X (`m`).

3. **Plik uruchomieniowy (`launch/interface.launch.py`)**:
   - Uruchamia jednocześnie węzeł sterowania oraz panel wykresów z konfigurowalnymi parametrami (`forward_speed`, `backward_speed`, `history_length`, `image_topic`, `cmd_vel_topic`).

4. **Konteneryzacja Docker Compose (`docker-compose.yml`)**:
   - **`drivers_container`** (`Dockerfile.drivers`): Bazuje na obrazie symulatora `ros2_fossbot_edu:latest`. Uruchamia symulator robota FossBot (`Gazebo` + `RViz2`), mostek komunikacyjny `ros_gz_bridge` oraz sterownik kamery (`usb_cam`).
   - **`custom_nodes_container`** (`Dockerfile.custom`): Buduje i uruchamia autorską paczkę `fossbot_interface` (`click_controller` + `dashboard_node`).

---

## Instrukcja uruchomienia od zera (Krok po kroku dla drugiej osoby)

### Krok 1: Pobranie i zbudowanie obrazu bazowego symulatora FOSSBotEduSim (wykonuje się tylko raz)

Otwórz terminal w Ubuntu i wykonaj po kolei:

~~~bash
cd ~
git clone https://github.com/chronis10/FOSSBotEduSim.git
cd ~/FOSSBotEduSim
git submodule update --init --recursive

# Dostosowanie uprawnień i silnika graficznego OGRE pod VirtualBox:
sudo chown -R $USER:$USER ~/FOSSBotEduSim
find ~/FOSSBotEduSim -type f \( -name "*.sdf" -o -name "*.xacro" -o -name "*.urdf" -o -name "*.py" \) -exec sed -i 's/ogre2/ogre/g' {} +

# Zbudowanie obrazu Docker symulatora (ros2_fossbot_edu:latest):
bash build_image.sh
~~~

### Krok 2: Sklonowanie tego repozytorium i przygotowanie plików

~~~bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src
git clone https://github.com/TWOJ_LOGIN_GITHUB/NAZWA_REPO.git fossbot_interface
cd fossbot_interface
chmod +x run_drivers.sh
~~~

### Krok 3: Uruchomienie całego systemu jedną komendą (Docker Compose)

~~~bash
cd ~/ros2_ws/src/fossbot_interface
xhost +local:docker
docker compose up --build
~~~

### Krok 4: Sterowanie robotem i zamykanie projektu

1. Po wpisaniu `docker compose up --build` otworzą się 4 okna: **RViz2**, **Gazebo**, **FossBot Click Controller** oraz **FossBot Real-Time Telemetry Dashboard**.
2. Jeśli symulacja w oknie **Gazebo** jest zapauzowana, kliknij pomarańczowy przycisk **Play (`▶`)** w lewym dolnym rogu okna Gazebo (skrypt startowy robi to również automatycznie po 6 sekundach).
3. Klikaj lewym przyciskiem myszy (LPM) w oknie **FossBot Click Controller** powyżej lub poniżej żółtej linii – robot w RViz2/Gazebo pojedzie do przodu lub do tyłu, a wykresy w oknie **Dashboard** zaczną rysować prędkość i pozycję na żywo. Kliknięcie prawym przyciskiem myszy (PPM) zatrzymuje robota.
4. Aby zatrzymać cały projekt i zamknąć wszystkie okna, wciśnij `Ctrl + C` w terminalu lub wpisz w nowym terminalu:

~~~bash
docker rm -f drivers_container custom_nodes_container
~~~
