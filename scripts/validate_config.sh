#!/bin/bash
# scripts/validate_config.sh
# Basic validation script for Ansible configuration

echo "Validating Ansible configuration..."

# Check if ansible.cfg exists
if [ ! -f "ansible.cfg" ]; then
    echo "ERROR: ansible.cfg not found"
    exit 1
fi

# Check if inventory exists
if [ ! -f "inventory/hosts.ini" ]; then
    echo "ERROR: inventory/hosts.ini not found"
    exit 1
fi

# Check if template exists
if [ ! -f "roles/aerohive_config/templates/ap_config.j2" ]; then
    echo "ERROR: ap_config.j2 template not found"
    exit 1
fi

# Validate YAML syntax
echo "Validating YAML syntax..."
for file in inventory/group_vars/*.yml inventory/group_vars/floors/*.yml host_vars/*.yml; do
    if [ -f "$file" ]; then
        python3 -c "import yaml; yaml.safe_load(open('$file'))" 2>/dev/null
        if [ $? -ne 0 ]; then
            echo "ERROR: Invalid YAML in $file"
            exit 1
        fi
    fi
done

echo "Configuration validation passed"

