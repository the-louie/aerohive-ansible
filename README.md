# Aerohive AP Configuration Management with Ansible

This project provides automated configuration management for Aerohive (Extreme Networks) access points using Ansible. The system pushes complete device configurations via SSH, ensuring consistent state across all APs.

## Project Overview

### Objectives
- **Centralized Configuration**: All AP configurations managed from a single location
- **Idempotent Deployment**: Configurations can be applied multiple times safely
- **Version Control**: All configurations tracked in Git
- **Automated Deployment**: Push configurations to multiple APs simultaneously
- **State Consistency**: Ensure all APs have correct, up-to-date configurations

### Key Features
- **Template-based Configuration**: Jinja2 templates with variable substitution
- **Per-AP Customization**: Individual settings for each access point
- **Complete Config Push**: Full configuration replacement (not incremental changes)
- **SSH-based Deployment**: Secure remote configuration via SSH

## Quick Start

### Prerequisites
- Linux control node (Ubuntu 20.04+ recommended)
- Python 3.8+
- Ansible 2.10+
- SSH access to all Aerohive APs

### Installation

```bash
# Install Ansible
pip3 install "ansible>=2.10,<2.13"

# Install required collections
ansible-galaxy collection install ansible.netcommon
```

### Initial Setup

1. **Test Connectivity**
   ```bash
   ansible-playbook playbooks/test_connectivity.yml
   ```

2. **Deploy to Single AP (Recommended First)**
   ```bash
   ansible-playbook playbooks/deploy_single.yml -e target_host=ap-one
   ```

3. **Deploy to All APs**
   ```bash
   ansible-playbook playbooks/deploy_all.yml
   ```

## Project Structure

```
aerohive-ansible/
├── ansible.cfg                 # Ansible configuration
├── inventory/                  # Inventory files
│   ├── hosts.ini              # Main inventory
│   └── group_vars/            # Group variable files
├── host_vars/                  # Host-specific variables
├── roles/                      # Ansible roles
│   └── aerohive_config/
│       ├── tasks/
│       └── templates/
├── playbooks/                  # Playbooks
├── files/backups/              # Configuration backups
├── scripts/                    # Utility scripts
└── docs/                       # Documentation
```

## Access Points

| Hostname | IP Address | Location | Config Version |
|----------|------------|----------|----------------|
| ap-one | 192.168.1.52 | Gripenbergsgatan Floor 1 | 26725337 |
| ap-two | 192.168.1.102 | Gripenbergsgatan Floor 2 | 76372675 |
| ap-three | 192.168.1.103 | Gripenbergsgatan Floor 2 | 30729884 |
| ap-four | 192.168.1.104 | Gripenbergsgatan Floor 1 | 33147548 |

## WiFi Networks (SSIDs)

| SSID | Purpose | Security | VLAN | Client Limit |
|------|---------|----------|------|--------------|
| wifi-iot | IoT devices | WPA2-PSK | 101 | 200 |
| wifi-new | Employee network | WPA2-PSK | 110 | 200 |
| wifi_guest | Guest access | WPA2-PSK | 100 | Unlimited |
| wifi | Legacy network | WPA2-PSK | 110 | Unlimited |

## Usage

### Check Configuration Status
```bash
ansible-playbook playbooks/check_config.yml
```

### Backup Current Configurations
```bash
./scripts/backup_config.sh
```

### Deploy to Specific Group
```bash
ansible-playbook playbooks/deploy_all.yml --limit floor1
```

## Documentation

### Operational Guides
- **docs/RUNBOOK.md**: Complete deployment and troubleshooting guide
- **docs/HOWTO_ADD_AP.md**: Step-by-step guide for adding new access points
- **docs/HOWTO_UPDATE_PSK.md**: Guide for updating WiFi network passwords
- **docs/HOWTO_ADD_WIFI.md**: Guide for adding new WiFi networks (SSIDs)

### Reference Documentation
- **docs/salt-implementation.md**: Original Salt implementation reference
- **docs/tutorial.md**: Ansible network automation tutorial
- **docs/video_summary1.md**: Ansible concepts summary

## Troubleshooting

See `docs/RUNBOOK.md` for detailed troubleshooting procedures.

Common issues:
- **Connection failures**: Verify SSH credentials and network connectivity
- **Template errors**: Check YAML syntax in variable files
- **Configuration errors**: Review generated config against example configs

## Security

Credentials are stored in plaintext YAML files suitable for air-gapped environments. For production use, consider implementing Ansible Vault (see Phase 8 in implementation plan).

## License

Proprietary - Copyright 2025 the_admin

