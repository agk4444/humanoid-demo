#!/bin/bash
# Install the robot's Muse custom commands.
#
# Copies robot/muse_command.py to /usr/local/bin/robot-cmd and the *.json
# command definitions to /etc/musegadget/commands.d/, then restarts the
# musegadget service so Muse sees them.
#
# Run from the project root on the Pi, with sudo:
#     sudo bash robot/install-muse-commands.sh
#
# The SDK README's trust check: when the service runs as root, the command
# files and their directory must be owned by root and must NOT be
# group- or world-writable. This script sets exactly that.
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
CMD_SRC="$PROJECT_DIR/robot/muse_command.py"
JSON_SRC="$PROJECT_DIR/robot/muse_commands"

if [ "$(id -u)" -ne 0 ]; then
    echo "Run this with sudo: sudo bash robot/install-muse-commands.sh" >&2
    exit 1
fi

# The robot code itself must live where robot-cmd expects it (ROBOT_HOME,
# default ~/humanoid-demo). Warn if it is not there for the install account.
if [ ! -f "$PROJECT_DIR/robot/robot.py" ]; then
    echo "Cannot find $PROJECT_DIR/robot/robot.py -- run from the project root." >&2
    exit 1
fi

echo "Installing robot-cmd ..."
install -o root -g root -m 755 "$CMD_SRC" /usr/local/bin/robot-cmd

echo "Installing command definitions ..."
mkdir -p /etc/musegadget/commands.d
install -o root -g root -m 644 "$JSON_SRC"/*.json /etc/musegadget/commands.d/

echo "Restarting musegadget ..."
systemctl restart musegadget
sleep 2
journalctl -u musegadget --no-pager -n 50 | grep -i commands || true

echo "Done. Muse should now see: robot.walk, robot.turn, robot.wave,"
echo "robot.nod, robot.say, robot.dance, robot.demo"
echo "Try in the Muse app: 'Make the robot wave and say hello.'"
