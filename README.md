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
- Linux control node (Debian 13 used for this guide)
- Python 3.8+ (included in Debian 13)
- Ansible (installed via apt, typically version 2.19+ on Debian 13)
- SSH access to all Aerohive APs
- Repository files copied to the control node (see Repository Setup below)

### Installation

**Note**: This guide is tested on Debian 13. For other distributions, adjust package manager commands accordingly.

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python and pip
sudo apt install python3 python3-pip python3-venv -y

# Install Ansible via apt (recommended for Debian)
sudo apt install ansible -y

# Install sshpass (required for password-based SSH authentication)
sudo apt install sshpass -y

# Verify Ansible installation
ansible --version

# Install required collections
ansible-galaxy collection install ansible.netcommon
```

**Note**: If you see a version warning about `cloud.common`, this is normal and can be ignored. The collection will still function correctly.

6. **Install pexpect (Required for Configuration Deployment)**
```bash
# Option 1: Install via apt (recommended for Debian/Ubuntu)
sudo apt install python3-pexpect

# Option 2: Install via pip in user space (if apt package not available)
pip3 install --user pexpect

# Option 3: Install in a virtual environment
python3 -m venv ~/venv
source ~/venv/bin/activate
pip install pexpect
```

**Note**: The deployment playbooks require `pexpect` for reliable interactive SSH session handling with Aerohive APs. Verify installation with:
```bash
python3 -c "import pexpect"
```

### Repository Setup

Before running playbooks, ensure the repository is available on the Ansible control node.

**Option A: Clone from Git (if repository is in version control)**
```bash
cd ~
git clone <repository-url> aerohive-ansible
cd aerohive-ansible
```

**Option B: Copy from External Source (for air-gapped environments)**
```bash
# If transferring from another machine via USB/network:
# 1. Copy the entire aerohive-ansible directory to the control node
# 2. Extract if compressed:
cd ~
tar -xzf aerohive-ansible.tar.gz
cd aerohive-ansible

# Verify structure
ls -la
# Should show: ansible.cfg, inventory/, playbooks/, roles/, etc.
```

**Option C: Manual Creation**
If files need to be created manually, follow the complete implementation plan in `docs/initial_plan_extended.md`.

### Initial Setup

1. **Navigate to Project Directory**
   ```bash
   cd ~/aerohive-ansible
   # Or wherever you placed the repository
   ```

2. **Verify Project Structure**
   ```bash
   # Check key files exist
   ls -la ansible.cfg inventory/hosts.ini playbooks/ roles/
   ```

3. **Fix Directory Permissions (Important)**
   ```bash
   # Ansible requires non-world-writable directories to read ansible.cfg
   chmod 755 .
   ```

4. **Test Connectivity**
   ```bash
   # If ansible.cfg is ignored, use -i flag to specify inventory
   ansible-playbook -i inventory/hosts.ini playbooks/test_connectivity.yml
   ```

5. **Deploy to Single AP (Recommended First)**
   ```bash
   ansible-playbook -i inventory/hosts.ini playbooks/deploy_single.yml -e target_host=ap-one
   ```

   **Note**: The deployment process will:
   - Push the complete configuration
   - Save configuration (persists across reboots)
   - Reboot the AP automatically (with auto-confirmation)
   - Wait for the AP to come back online (up to 5 minutes)
   - Verify the configuration after reboot

6. **Deploy to All APs**
   ```bash
   ansible-playbook -i inventory/hosts.ini playbooks/deploy_all.yml
   ```

   **Note**: Each AP will be rebooted sequentially. The playbook waits for each AP to come back online before proceeding to the next one.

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

### Common Installation Issues (Debian 13)

**Problem: pip3 command not found**
```bash
# Solution: Install python3-pip
sudo apt install python3-pip -y
```

**Problem: externally-managed-environment error**
```
error: externally-managed-environment
```

**Solution**: Use apt to install Ansible instead of pip:
```bash
sudo apt install ansible -y
```

**Note**: Debian 13 uses apt-managed Python packages. Using `apt install ansible` is the recommended approach and avoids the externally-managed-environment restriction.

**Problem: Collection version warning**
```
[WARNING]: Collection cloud.common does not support Ansible version 2.19.4
```

**Solution**: This warning can be safely ignored. The `ansible.netcommon` collection will function correctly despite the version warning.

**Problem: World writable directory warning**
```
[WARNING]: Ansible is being run in a world writable directory, ignoring it as an ansible.cfg source
```

**Solution**: Fix directory permissions and explicitly specify inventory:
```bash
# Fix directory permissions
chmod 755 .

# Or use -i flag to specify inventory explicitly
ansible-playbook -i inventory/hosts.ini playbooks/deploy_single.yml -e target_host=ap-one
```

**Problem: No inventory was parsed / provided hosts list is empty**
```
[WARNING]: No inventory was parsed, only implicit localhost is available
[WARNING]: Could not match supplied host pattern, ignoring: ap-one
```

**Solutions**:
1. Use `-i` flag to specify inventory: `ansible-playbook -i inventory/hosts.ini playbooks/deploy_single.yml -e target_host=ap-one`
2. Fix directory permissions (see above) so ansible.cfg is read
3. Verify inventory file exists: `test -f inventory/hosts.ini`

**Problem: Playbook not found**
```
[ERROR]: the playbook: playbooks/test_connectivity.yml could not be found
```

**Solutions**:
1. Verify you're in the correct directory: `pwd` should show the project root
2. Check repository files are present: `ls -la playbooks/`
3. Ensure repository was copied/transferred correctly (see Repository Setup section)
4. Verify file permissions: `chmod +x scripts/*.sh`

### Common Operational Issues

- **Connection failures**: Verify SSH credentials and network connectivity
- **Template errors**: Check YAML syntax in variable files
- **Configuration errors**: Review generated config against example configs

## Security

Credentials are stored in plaintext YAML files suitable for air-gapped environments. For production use, consider implementing Ansible Vault (see Phase 8 in implementation plan).

## License

Proprietary - Copyright 2025 the_admin

