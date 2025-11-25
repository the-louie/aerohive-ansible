#!/bin/bash
# scripts/backup_config.sh
AP_LIST="ap-one ap-two ap-three ap-four"
BACKUP_DIR="files/backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

for ap in $AP_LIST; do
  ssh admin@$(ansible-inventory --host $ap | grep ansible_host | cut -d'"' -f4) "show running-config" > "$BACKUP_DIR/${ap}.conf"
done

