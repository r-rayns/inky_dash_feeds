#!/usr/bin/env bash

#==============================================================================
# Logger
#==============================================================================

# Reset
Colour_Off=''

# Colours
Red=''
Green=''
White=''
Yellow=''

# Bold
Bold_White=''
Bold_Green=''
Bold_Yellow=''

# -t 1 returns true if stdout is connected to a terminal and false if it is being redirected to a file or pipe
# If the script will output to the terminal then we setup ANSI colour codes
if [[ -t 1 ]]; then
  Colour_Off='\033[0m' # Text Reset

  Red='\033[0;31m'
  Green='\033[0;32m'
  White='\033[0;2m'
  Yellow='\033[0;33m'

  Bold_Green='\033[1;32m'
  Bold_White='\033[1m'
  Bold_Yellow='\033[1;33m'
fi

error() {
  echo -e "${Red}error${Colour_Off}:" "$@" >&2
  exit 1
}

# Logging functions write to stderr (>&2) so output is not captured when
# functions are called via $() command substitution
info() {
  echo -e "${White}$* ${Colour_Off}" >&2
}

info_bold() {
  echo -e "${Bold_White}$* ${Colour_Off}" >&2
}

success() {
  echo -e "${Green}$* ${Colour_Off}" >&2
}

success_bold() {
  echo -e "${Bold_Green}$* ${Colour_Off}" >&2
}

warning() {
  echo -e "${Yellow}$* ${Colour_Off}" >&2
}

warning_bold() {
  echo -e "${Bold_Yellow}$* ${Colour_Off}" >&2
}

#==============================================================================
# Configuration Variables
#==============================================================================

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${REPO_DIR}/.venv"
FEED_NAME=""
FEED_DIR=""
SERVICE_NAME=""
SERVICE_FILE=""

#==============================================================================
# Functions
#==============================================================================

# The script will exit with an error if not run as root.
# Root is required for things such as enabling I2C/SPI and writing to /opt/ and /etc/systemd/system
check_root() {
  # $EUID is a bash variable containing the effective user ID
  # Root user has ID 0, so we use this to check user is root
  if [[ $EUID -ne 0 ]]; then
    error "This script must be run as root (use sudo)"
  fi
}

install_status() {
  [[ -f /etc/systemd/system/${1}.service ]] &&
    echo "${Green}installed${Colour_Off}" ||
    echo "${White}not installed${Colour_Off}"
}

select_feed() {
  echo
  local action="install"
  [[ "${1}" == "--uninstall" ]] && action="uninstall"
  [[ "${1}" == "--update" ]] && action="update"
  info_bold "Which feed would you like to ${action}?"

  echo
  echo -e "  ${Bold_White}1)${Colour_Off} UK Energy  ($(install_status inky_uk_energy))"
  echo -e "  ${Bold_White}2)${Colour_Off} YT Capture ($(install_status inky_yt_capture))"
  echo -e "  ${Bold_White}3)${Colour_Off} Weather    ($(install_status inky_weather))"
  echo
  read -rp "Enter choice [1-3]: " choice
  echo

  case $choice in
  1)
    FEED_NAME="UK Energy"
    FEED_DIR="${REPO_DIR}/feeds/uk_energy"
    SERVICE_NAME="inky_uk_energy"
    ;;
  2)
    FEED_NAME="YT Capture"
    FEED_DIR="${REPO_DIR}/feeds/yt_capture"
    SERVICE_NAME="inky_yt_capture"
    ;;
  3)
    FEED_NAME="Weather"
    FEED_DIR="${REPO_DIR}/feeds/weather"
    SERVICE_NAME="inky_weather"
    ;;
  *)
    error "Invalid choice: '${choice}'"
    ;;
  esac

  SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"
}

check_python() {
  if ! command -v python3 &>/dev/null; then
    error "python3 not found. Please install Python 3 and rerun this script"
  fi
  success "✓ python3 is installed"
}

check_env() {
  local env_file="${FEED_DIR}/.env"
  if [[ ! -f "$env_file" ]]; then
    warning "⚠ No .env file found at ${env_file}"
    warning "  Please create one before starting the service (see .env.example)"
    warning "  The service will fail to start without it"
  else
    success "✓ .env file found"
  fi
}

# Feeds that render HTML to PNG list playwright in their requirements and need a browser
needs_playwright() {
  grep -q '^playwright==' "${FEED_DIR}/requirements.txt"
}

install_dependencies() {
  # Use the user who invoked sudo, otherwise use the current user
  local service_user="${SUDO_USER:-$USER}"

  info_bold "Creating virtual environment..."
  if ! sudo -u "$service_user" python3 -m venv "$VENV_DIR"; then
    error "Failed to create virtual environment"
  fi
  success "✓ Virtual environment created at ${VENV_DIR}"

  info_bold "Installing dependencies..."
  # Run pip from REPO_DIR so the relative path -e ./common in requirements.txt resolves correctly
  if ! sudo -u "$service_user" bash -c "cd '${REPO_DIR}' && '${VENV_DIR}/bin/pip' install -q -r '${FEED_DIR}/requirements.txt'"; then
    error "Failed to install dependencies"
  fi
  success "✓ Dependencies installed"

  if needs_playwright; then
    info_bold "Installing Playwright browsers..."
    if ! sudo -u "$service_user" "${VENV_DIR}/bin/playwright" install chromium; then
      error "Failed to install Playwright browsers"
    fi
    success "✓ Playwright browsers installed"
  fi
}

create_service() {
  local service_user="${SUDO_USER:-$USER}"

  info_bold "Creating systemd service..."

  cat >"$SERVICE_FILE" <<EOF
[Unit]
Description=Inky ${FEED_NAME} feed
After=network.target

[Service]
User=${service_user}
WorkingDirectory=${FEED_DIR}
ExecStart=${VENV_DIR}/bin/python -m src.app --server
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

  success "✓ Service file created at ${SERVICE_FILE}"

  systemctl daemon-reload
  systemctl enable "$SERVICE_NAME"
  success "✓ Service enabled to start on boot"
}

uninstall() {
  if [[ -f "$SERVICE_FILE" ]]; then
    if systemctl is-active --quiet "$SERVICE_NAME"; then
      info_bold "Stopping ${FEED_NAME} service..."
      systemctl stop "$SERVICE_NAME"
      success "✓ Service stopped"
    fi

    systemctl disable "$SERVICE_NAME"
    success "✓ Service disabled"

    rm "$SERVICE_FILE"
    success "✓ Service file removed"

    systemctl daemon-reload
    success "✓ systemd reloaded"
  else
    warning "No service file found at ${SERVICE_FILE}, skipping"
  fi

  echo
  success_bold "=== ${FEED_NAME} uninstalled ==="
  echo
}

start_service() {
  info_bold "Starting ${FEED_NAME} service..."
  systemctl start "$SERVICE_NAME"

  if systemctl is-active --quiet "$SERVICE_NAME"; then
    success_bold "✓ ${FEED_NAME} service is running"
  else
    warning "⚠ Service may not have started, check logs with:"
    warning "  sudo journalctl -u ${SERVICE_NAME} -f"
  fi
}

print_instructions() {
  echo
  info_bold "=== Useful Commands ==="
  echo
  info "Start:  sudo systemctl start ${SERVICE_NAME}"
  info "Stop:   sudo systemctl stop ${SERVICE_NAME}"
  info "Status: sudo systemctl status ${SERVICE_NAME}"
  info "Logs:   sudo journalctl -u ${SERVICE_NAME} -f"
  echo
}

update() {
  local service_user="${SUDO_USER:-$USER}"

  echo
  info_bold "=== Updating Inky ${FEED_NAME} ==="
  echo

  # Pull latest code from the remote
  info_bold "Pulling latest code..."
  if ! sudo -u "$service_user" git -C "$REPO_DIR" pull; then
    error "git pull failed"
  fi
  success "✓ Code updated"

  # Sync dependencies in case requirements.txt changed
  info_bold "Updating dependencies..."
  if ! sudo -u "$service_user" bash -c "cd '${REPO_DIR}' && '${VENV_DIR}/bin/pip' install -q -r '${FEED_DIR}/requirements.txt'"; then
    error "Failed to update dependencies"
  fi
  success "✓ Dependencies updated"

  if needs_playwright; then
    info_bold "Updating Playwright browsers..."
    if ! sudo -u "$service_user" "${VENV_DIR}/bin/playwright" install chromium; then
      error "Failed to update Playwright browsers"
    fi
    success "✓ Playwright browsers updated"
  fi

  info_bold "Restarting service..."
  systemctl restart "$SERVICE_NAME"

  if systemctl is-active --quiet "$SERVICE_NAME"; then
    success_bold "✓ ${FEED_NAME} service restarted successfully"
  else
    warning "⚠ Service may not have started, check logs with:"
    warning "  sudo journalctl -u ${SERVICE_NAME} -f -n 100"
  fi

  echo
  success_bold "=== Update complete ==="
  echo
}

main() {
  check_root
  select_feed "$@"

  if [[ "${1}" == "--uninstall" ]]; then
    uninstall
    exit 0
  fi

  if [[ "${1}" == "--update" ]]; then
    update
    exit 0
  fi

  echo
  info_bold "=== Installing Inky ${FEED_NAME} ==="
  echo

  check_python
  check_env
  echo

  install_dependencies
  echo

  create_service
  echo

  start_service
  print_instructions

  success_bold "=== Installation complete ==="
  echo
}

# Execute the main installation function (entry point)
main "$@"
