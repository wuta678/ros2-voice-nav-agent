#!/bin/bash
ps aux | grep -iE 'gzserver|gzclient|slam|exp_drive|ros2|launch|robot_state|joint_state|python3.*nav2' | grep -v grep