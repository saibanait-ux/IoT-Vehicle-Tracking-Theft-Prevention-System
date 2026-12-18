🚗 IoT Vehicle Tracking & Theft Prevention System
  

📌 Project Overview

The IoT Vehicle Tracking & Theft Prevention System is a Python-based interactive dashboard that demonstrates how IoT technology can support vehicle monitoring, location tracking, and theft prevention.

The project simulates a connected vehicle environment where GPS coordinates, vehicle speed, geofencing, security alerts, and remote engine-lock commands can be monitored through a Streamlit dashboard.

It helps demonstrate how vehicle telematics systems can be designed to improve vehicle security and support fleet management operations.

Note: This project is a software-based simulation. It does not currently connect to physical GPS hardware, an ESP32, a real vehicle, or a live IoT cloud service.

---

🎯 Project Objectives

- Demonstrate GPS-based vehicle location monitoring.
- Simulate real-time vehicle movement and speed updates.
- Implement geofencing to monitor vehicle boundaries.
- Detect simulated unauthorised vehicle movement.
- Demonstrate remote engine lock/unlock functionality.
- Generate security alerts for suspicious activity.
- Analyse vehicle movement and historical GPS records.

---

⚙️ Key Features

1. 📍 GPS Vehicle Tracking

- Displays simulated vehicle coordinates.
- Shows vehicle movement on an interactive map.
- Maintains a history of generated GPS updates.
- Displays vehicle speed and location information.

2. 🗺️ Geofencing System

- Defines a virtual geographical boundary.
- Calculates the distance between the vehicle and its registered location.
- Identifies whether the vehicle is inside or outside the permitted boundary.
- Generates an alert when a locked vehicle moves outside the geofence.

3. 🔐 Vehicle Security & Theft Detection

- Simulates suspicious vehicle movement.
- Detects movement when the virtual engine is locked.
- Uses a speed threshold to identify suspicious activity.
- Records security alerts in the dashboard.

4. 🔒 Remote Engine Lock/Unlock Simulation

- Provides interactive lock and unlock controls.
- Demonstrates how remote vehicle control could work in an IoT environment.
- Updates the simulated vehicle security status.

5. 📊 Vehicle Analytics Dashboard

- Displays vehicle monitoring metrics.
- Analyses historical GPS records.
- Visualises vehicle speed and movement trends.
- Provides date-based filtering.
- Supports CSV data export.

6. 🚨 Security Alert Monitoring

- Displays generated security notifications.
- Records simulated theft attempts.
- Helps users review vehicle security events.

7. 🧪 System Testing

- Tests geographical distance calculations.
- Checks geofence boundary conditions.
- Demonstrates the movement threshold used in security monitoring.

---

🏗️ System Architecture

The project demonstrates the following conceptual IoT architecture:

        GPS MODULE
            |
            v
          ESP32
            |
            v
      Wi-Fi / MQTT / HTTP
            |
            v
       CLOUD PLATFORM
            |
            v
    VEHICLE MONITORING
        DASHBOARD
            |
      +-----+------+
      |            |
      v            v
  GPS TRACKING  SECURITY ALERTS
      |            |
      v            v
   ANALYTICS   LOCK / UNLOCK
                 COMMAND

Implementation in this repository: The hardware and cloud communication layers are represented through Python simulation. The Streamlit dashboard displays and processes simulated vehicle data.

---

🛠️ Technologies Used

Technology| Purpose
Python| Core programming language
Streamlit| Interactive web dashboard
Pandas| Data handling and analysis
Folium| Interactive geographical map
Streamlit-Folium| Map integration with Streamlit
Plotly| Interactive data visualisation
Math| Geographical distance calculations
GitHub| Version control and project hosting
Streamlit Community Cloud| Application deployment

---

📂 Project Structure

iot-vehicle-tracking-theft-prevention-system/
│
├── main.py
│
├── requirements.txt
│
├── README.md
│
└── .gitignore

---

🚀 Installation & Execution

Step 1: Clone the Repository

git clone https://github.com/saibanait-ux/iot-vehicle-tracking-theft-prevention-system.git

Step 2: Open the Project Folder

cd iot-vehicle-tracking-theft-prevention-system

Step 3: Install Dependencies

pip install -r requirements.txt

Step 4: Run the Streamlit Application

streamlit run main.py

The dashboard will open in your browser.

---

☁️ Deployment

This project can be deployed using Streamlit Community Cloud.

Deployment steps:

1. Push the project files to GitHub.
2. Open Streamlit Community Cloud.
3. Connect your GitHub account.
4. Select this repository.
5. Select the "main" branch.
6. Set the main file path to "main.py".
7. Deploy the application.

After successful deployment, the dashboard will be accessible through a public application link.

---


## 📸 Project Screenshots

### 1. Dashboard Overview
![Dashboard Overview](./IMG_20261218_152519.jpg)

### 2. GPS Vehicle Tracking
![GPS Vehicle Tracking](./IMG_20261218_152542.jpg)

### 3. Vehicle Analytics Dashboard
![Vehicle Analytics](./IMG_20261218_152606.jpg)

### 4. Security & Theft Detection
![Security Monitoring](./IMG_20261218_152627.jpg)


🌍 Real-World Applications

This project demonstrates concepts relevant to several industries:

Industry| Potential Application
Fleet Management| Monitoring delivery and commercial vehicles
Vehicle Security| Detecting suspicious vehicle movement
Transportation| Monitoring vehicle routes and speed
School Transportation| Tracking school bus locations
Logistics| Analysing vehicle movement and operational data
Emergency Services| Supporting vehicle location monitoring

---

🔮 Future Improvements

The project can be extended with:

- Physical ESP32 and GPS module integration.
- Live GPS data collection.
- MQTT-based communication.
- Firebase or other cloud database integration.
- Real SMS and email notifications.
- Google Maps integration.
- Machine learning-based suspicious movement detection.
- Persistent storage of vehicle tracking history.
- Secure authentication and user management.

---

📚 Learning Outcomes

Through this project, I explored and practised:

- Python application development.
- Data processing using Pandas.
- Interactive dashboard development using Streamlit.
- Geographical distance calculation using the Haversine formula.
- GPS tracking concepts.
- Geofencing and security monitoring logic.
- Data visualisation using Plotly.
- Interactive maps using Folium.
- GitHub repository management.
- Cloud application deployment.

---

⚠️ Project Limitations

This is an educational software simulation, not a production-ready vehicle tracking system.

- GPS coordinates and vehicle movement are simulated.
- ESP32 and physical GPS hardware are not connected.
- MQTT and cloud communication are not active.
- Engine lock/unlock controls operate only within the application.
- Notifications are simulated; actual SMS and email delivery are not configured.
- Data history is maintained in the active application session and is not guaranteed to persist after a session restarts.

Physical vehicle integration would require suitable hardware, secure communication, professional electrical design, and extensive safety testing.

---

👨‍💻 Developer

Sai Devendra Banait

CSE – Data Science Student

Interested in Python, Data Analytics, IoT, and AI-powered solutions.

🔗 GitHub: https://github.com/saibanait-ux


## 🌐 Live Demo

Experience the deployed IoT Vehicle Tracking & Theft Prevention System:

🚀 **[Open Live Application](https://iot-vehicle-tracking-theft-prevention-system-ajo8uc3ufxcngcrre.streamlit.app/)**

The application demonstrates simulated GPS tracking, interactive vehicle monitoring, geofencing, security alerts, vehicle analytics, and virtual engine lock/unlock controls.

**Deployment Platform:** Streamlit Community Cloud


⭐ Support

If you find this project interesting, consider giving the repository a ⭐ on GitHub.

Thank you for exploring this project!
