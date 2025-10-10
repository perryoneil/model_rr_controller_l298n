#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
#  rr_client_pyqt.py
#  
#  Copyright 2025  <perry@perrypi2>
#  
#  This program is free software; you can redistribute it and/or modify
#  it under the terms of the GNU General Public License as published by
#  the Free Software Foundation; either version 2 of the License, or
#  (at your option) any later version.
#  
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#  
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software
#  Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston,
#  MA 02110-1301, USA.
#  
#  

import sys
import socket
import json
import logging
import argparse
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QPushButton, 
                             QSlider, QVBoxLayout, QHBoxLayout)
from PyQt5.QtCore import Qt

# Parse command line arguments
parser = argparse.ArgumentParser(description='Model Railroad Client')
parser.add_argument('--log-level', '-l', 
                    choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
                    default='INFO',
                    help='Set the logging level (default: INFO)')
parser.add_argument('--log-file', '-f',
                    help='Specify log file name (default: auto-generated with timestamp)')
args = parser.parse_args()

# Set up logging
log_filename = args.log_file if args.log_file else f'model_rr_client_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'

logging.basicConfig(
    level=getattr(logging, args.log_level),
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
logger.info(f"Log level set to: {args.log_level}")

rpi_name = "perrypi5"
rpi_port = 9916

logger.info(f"Starting Model Railroad Client - Server: {rpi_name}:{rpi_port}")

group0_actions = {
    'group0_nb' :
        {
        'track0_nb' : {'server' : (rpi_name, rpi_port)},
        'track1_nb' : {'server' : (rpi_name, rpi_port)},
        'track2_nb' : {'server' : (rpi_name, rpi_port)},
        'track3_nb' : {'server' : (rpi_name, rpi_port)}
        },
    'group0_sb' :
        {
        'track0_sb' : {'server' : (rpi_name, rpi_port)},
        'track1_sb' : {'server' : (rpi_name, rpi_port)},
        'track2_sb' : {'server' : (rpi_name, rpi_port)},
        'track3_sb' : {'server' : (rpi_name, rpi_port)}
        },
    'group0_stop' :
        {
        'track0_stop' : {'server' : (rpi_name, rpi_port)},
        'track1_stop' : {'server' : (rpi_name, rpi_port)},
        'track2_stop' : {'server' : (rpi_name, rpi_port)},
        'track3_stop' : {'server' : (rpi_name, rpi_port)}
        },
    'group0_speed' :
        {
        'track0_speed' : {'server' : (rpi_name, rpi_port)},
        'track1_speed' : {'server' : (rpi_name, rpi_port)},
        'track2_speed' : {'server' : (rpi_name, rpi_port)},
        'track3_speed' : {'server' : (rpi_name, rpi_port)}
        }
    }

logger.info(f'Configured devices: {list(group0_actions.keys())}')


def send_command(server, action, speed=None):
    """Helper function to send commands with error handling and logging"""
    try:
        logger.info(f"Connecting to {server[0]}:{server[1]} for action '{action}'" + 
                   (f" with speed {speed}" if speed is not None else ""))
        
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.settimeout(5.0)  # 5 second timeout
        client_socket.connect(server)
        
        if speed is not None:
            json_data = json.dumps({"action": action, "speed": speed})
        else:
            json_data = json.dumps({"action": action})
        
        logger.debug(f"Sending JSON: {json_data}")
        client_socket.sendall(json_data.encode('utf-8'))
        client_socket.close()
        
        logger.info(f"Successfully sent command '{action}'" + 
                   (f" with speed {speed}" if speed is not None else ""))
        
    except socket.timeout:
        logger.error(f"Timeout connecting to {server[0]}:{server[1]} for action '{action}'")
    except ConnectionRefusedError:
        logger.error(f"Connection refused to {server[0]}:{server[1]} - is the server running?")
    except Exception as e:
        logger.error(f"Error sending command '{action}' to {server[0]}:{server[1]}: {str(e)}")


class ModelRailroadClient(QMainWindow):
    def __init__(self):
        super().__init__()
        # Store slider references
        self.group0_slider = None
        self.track_sliders = {}
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle('Model Railroad Client')
        self.setGeometry(100, 100, 800, 400)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Create control rows
        self.create_group0_row(main_layout)
        self.create_track_row(main_layout, 0)
        self.create_track_row(main_layout, 1)
        self.create_track_row(main_layout, 2)
        self.create_track_row(main_layout, 3)
        self.create_switch_row(main_layout)
        
        logger.info("GUI initialized")
        
    def create_group0_row(self, parent_layout):
        """Create Group 0 control row"""
        row_layout = QHBoxLayout()
        
        # NB Button
        nb_btn = QPushButton('Group 0 NB')
        nb_btn.setFixedSize(120, 40)
        nb_btn.clicked.connect(self.group0_nb)
        row_layout.addWidget(nb_btn)
        
        # SB Button
        sb_btn = QPushButton('Group 0 SB')
        sb_btn.setFixedSize(120, 40)
        sb_btn.clicked.connect(self.group0_sb)
        row_layout.addWidget(sb_btn)
        
        # Stop Button
        stop_btn = QPushButton('Group 0 Stop')
        stop_btn.setFixedSize(120, 40)
        stop_btn.clicked.connect(self.group0_stop)
        row_layout.addWidget(stop_btn)
        
        # Speed Slider
        slider = QSlider(Qt.Horizontal)
        slider.setMinimum(0)
        slider.setMaximum(255)
        slider.setFixedSize(200, 40)
        slider.valueChanged.connect(self.group0_speed)
        self.group0_slider = slider  # Store reference
        row_layout.addWidget(slider)
        
        row_layout.addStretch()
        parent_layout.addLayout(row_layout)
        
    def create_track_row(self, parent_layout, track_num):
        """Create track control row"""
        row_layout = QHBoxLayout()
        
        # NB Button
        nb_btn = QPushButton(f'Track {track_num} NB')
        nb_btn.setFixedSize(120, 40)
        nb_btn.clicked.connect(lambda: self.track_nb(track_num))
        row_layout.addWidget(nb_btn)
        
        # SB Button
        sb_btn = QPushButton(f'Track {track_num} SB')
        sb_btn.setFixedSize(120, 40)
        sb_btn.clicked.connect(lambda: self.track_sb(track_num))
        row_layout.addWidget(sb_btn)
        
        # Stop Button
        stop_btn = QPushButton(f'Track {track_num} Stop')
        stop_btn.setFixedSize(120, 40)
        stop_btn.clicked.connect(lambda: self.track_stop(track_num))
        row_layout.addWidget(stop_btn)
        
        # Speed Slider
        slider = QSlider(Qt.Horizontal)
        slider.setMinimum(0)
        slider.setMaximum(255)
        slider.setFixedSize(200, 40)
        slider.valueChanged.connect(lambda val: self.track_speed(track_num, val))
        self.track_sliders[track_num] = slider  # Store reference
        row_layout.addWidget(slider)
        
        row_layout.addStretch()
        parent_layout.addLayout(row_layout)
        
    def create_switch_row(self, parent_layout):
        """Create switch control row"""
        row_layout = QHBoxLayout()
        
        # Switch 0 Direct
        sw0_direct = QPushButton('Switch 0 Direct')
        sw0_direct.setFixedSize(150, 40)
        sw0_direct.clicked.connect(self.switch0_direct)
        row_layout.addWidget(sw0_direct)
        
        # Switch 0 Diverge
        sw0_diverge = QPushButton('Switch 0 Diverge')
        sw0_diverge.setFixedSize(150, 40)
        sw0_diverge.clicked.connect(self.switch0_diverge)
        row_layout.addWidget(sw0_diverge)
        
        # Switch 1 Direct
        sw1_direct = QPushButton('Switch 1 Direct')
        sw1_direct.setFixedSize(150, 40)
        sw1_direct.clicked.connect(self.switch1_direct)
        row_layout.addWidget(sw1_direct)
        
        # Switch 1 Diverge
        sw1_diverge = QPushButton('Switch 1 Diverge')
        sw1_diverge.setFixedSize(150, 40)
        sw1_diverge.clicked.connect(self.switch1_diverge)
        row_layout.addWidget(sw1_diverge)
        
        row_layout.addStretch()
        parent_layout.addLayout(row_layout)
    
    # Group 0 methods
    def group0_nb(self):
        logger.info("GROUP COMMAND: Group 0 Northbound")
        for action in group0_actions['group0_nb']:
            send_command(group0_actions['group0_nb'][action]['server'], action)
    
    def group0_sb(self):
        logger.info("GROUP COMMAND: Group 0 Southbound")
        for action in group0_actions['group0_sb']:
            send_command(group0_actions['group0_sb'][action]["server"], action)
    
    def group0_stop(self):
        logger.info("GROUP COMMAND: Group 0 Stop")
        # Set slider to 0
        if self.group0_slider:
            self.group0_slider.setValue(0)
        for action in group0_actions['group0_stop']:
            send_command(group0_actions['group0_stop'][action]['server'], action)
    
    def group0_speed(self, val):
        # If speed is between 1 and 40, send 40 instead
        speed_to_send = 40 if 1 <= val <= 40 else val
        logger.info(f"GROUP COMMAND: Group 0 Speed slider at {val}, sending {speed_to_send}")
        for action in group0_actions['group0_speed']:
            send_command(group0_actions['group0_speed'][action]['server'], action, int(speed_to_send))
    
    # Track methods
    def track_nb(self, track_num):
        logger.info(f"Track {track_num}: Northbound")
        send_command((rpi_name, rpi_port), f"track{track_num}_nb")
    
    def track_sb(self, track_num):
        logger.info(f"Track {track_num}: Southbound")
        send_command((rpi_name, rpi_port), f"track{track_num}_sb")
    
    def track_stop(self, track_num):
        logger.info(f"Track {track_num}: Stop")
        # Set slider to 0
        if track_num in self.track_sliders:
            self.track_sliders[track_num].setValue(0)
        send_command((rpi_name, rpi_port), f"track{track_num}_stop")
    
    def track_speed(self, track_num, val):
        # If speed is between 1 and 40, send 40 instead
        speed_to_send = 50 if 1 <= val <= 50 else val
        logger.info(f"Track {track_num}: Speed slider at {val}, sending {speed_to_send}")
        send_command((rpi_name, rpi_port), f"track{track_num}_speed", int(speed_to_send))
    
    # Switch methods
    def switch0_direct(self):
        logger.info("Switch 0: Direct")
        send_command((rpi_name, rpi_port), "switch0_direct")
    
    def switch0_diverge(self):
        logger.info("Switch 0: Diverge")
        send_command((rpi_name, rpi_port), "switch0_diverge")
    
    def switch1_direct(self):
        logger.info("Switch 1: Direct")
        send_command((rpi_name, rpi_port), "switch1_direct")
    
    def switch1_diverge(self):
        logger.info("Switch 1: Diverge")
        send_command((rpi_name, rpi_port), "switch1_diverge")
    
    def closeEvent(self, event):
        """Handle window close event"""
        logger.info("Closing Model Railroad Client")
        event.accept()


def main():
    logger.info("Initializing GUI")
    app = QApplication(sys.argv)
    window = ModelRailroadClient()
    window.show()
    logger.info("GUI initialized - Starting main loop")
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
    logger.info("Application terminated")
