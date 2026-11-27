# DELIVERY_DB — Development Environment Setup Manual

> **Audience:** All project teammates  
> **Platform:** Windows 11, 64-bit  
> **IDE:** Visual Studio Code  
> **Application language:** Python  
> **Architecture:** Tkinter UI → Service layer → Repository layer → MySQL / MongoDB  
> **Database deployment:** Local native Windows services (Option A)

**Version baseline checked:** 20 November 2026  
**Repository:** <https://github.com/smatthews75-hub/DELIVERY_DB>

This manual establishes a common local development environment. Follow it in order. Do not assume that two teammates have equivalent installations merely because both can open MySQL Workbench or MongoDB Compass.

---

## Contents

1. [Purpose and reproducibility rules](#1-purpose-and-reproducibility-rules)
2. [Project overview and target repository structure](#2-project-overview-and-target-repository-structure)
3. [Standard versions and required components](#3-standard-versions-and-required-components)
4. [Audit your existing Windows installation](#4-audit-your-existing-windows-installation)
5. [Install and configure MySQL Community Server](#5-install-and-configure-mysql-community-server)
6. [Install and configure MongoDB Community Server](#6-install-and-configure-mongodb-community-server)
7. [Start and verify both database services](#7-start-and-verify-both-database-services)
8. [Configure the Python project environment](#8-configure-the-python-project-environment)
9. [Install and pin Python packages](#9-install-and-pin-python-packages)
10. [Configure local connection settings](#10-configure-local-connection-settings)
11. [Verify Python connectivity to both databases](#11-verify-python-connectivity-to-both-databases)
12. [Everyday development startup procedure](#12-everyday-development-startup-procedure)
13. [Git, VS Code, and team collaboration rules](#13-git-vs-code-and-team-collaboration-rules)
14. [Troubleshooting](#14-troubleshooting)
15. [Version upgrade policy](#15-version-upgrade-policy)
16. [Completion checklist](#16-completion-checklist)
17. [Official references](#17-official-references)

---

# 1. Purpose and reproducibility rules

The goal is that every teammate can:

1. Clone the same GitHub repository.
2. Use a Python version within the agreed 3.12.x–3.14.x range and the same pinned package versions.
3. Run the same MySQL and MongoDB server versions with the same local ports and service conventions.
4. Initialize an equivalent database schema and development dataset from version-controlled project materials.
5. Run the Python application using the same configuration contract.
6. Diagnose environment problems without relying on another teammate's machine-specific settings.

A Python virtual environment alone does **not** reproduce the entire system. It isolates Python packages, but does not install or configure MySQL Server or MongoDB Server. This manual therefore standardizes four things separately:

| Area | What the team standardizes | Where it is controlled |
|---|---|---|
| Operating environment | Windows 11 64-bit | Team agreement |
| Python runtime and libraries | CPython 3.12.x–3.14.x and pinned packages | Installed Python, project `.venv`, `requirements.txt` |
| Database engines | MySQL 9.7.4 LTS and MongoDB 9.0.8 | Official installers and Windows services |
| Database structure and sample data | SQL scripts, MongoDB initialization/index scripts, and seed data | Git repository |

## 1.1 Important distinction: client tools versus database servers

The database server is the actual program that stores data and listens for database connections. Management applications are clients that connect to that server. Python uses its own drivers and does not need Workbench or Compass installed.

| Component | Required for the Python application? | Role |
|---|---:|---|
| MySQL Community Server (`mysqld`) | **Yes** | Runs the relational database engine |
| MySQL Connector/Python | **Yes** | Python driver for MySQL |
| MySQL Workbench | No | Optional graphical SQL administration client |
| MySQL Shell | No | Optional MySQL command-line client; not required for the basic setup |
| MongoDB Community Server (`mongod`) | **Yes** | Runs the document database engine |
| PyMongo | **Yes** | Python driver for MongoDB |
| MongoDB Compass | No | Optional graphical MongoDB client |
| MongoDB Shell (`mongosh`) | No, but recommended for diagnostics | Optional command-line MongoDB client; install separately if absent |
| Tkinter | **Yes for the GUI, but normally bundled with Python** | Python's standard Tcl/Tk graphical interface |

**Do not confuse installing Compass with installing MongoDB Server.** Compass can be installed without a local server. Likewise, Workbench is not a substitute for MySQL Server.

## 1.2 Local-only development model

Each teammate will run their own database instances on their own computer. The Python application will connect to `127.0.0.1`, which means the local computer itself.

The standard connection endpoints are:

| Service | Host | Port | Protocol / purpose |
|---|---|---:|---|
| MySQL | `127.0.0.1` | `13306` | MySQL classic TCP protocol |
| MongoDB | `127.0.0.1` | `37017` | MongoDB wire protocol |

Do not open these database ports to the public Internet or the local network for this project. The application and database servers run on the same computer. MySQL's optional X Protocol port (`33060`) is not used by this application.

---

# 2. Project overview and target repository structure

## 2.1 GitHub repository

The team repository is:

<https://github.com/smatthews75-hub/DELIVERY_DB>

Clone the repository rather than downloading separate copies of individual source files. The shared Git history is the source of truth for application code, database scripts, documentation, and dependency pins.

The repository currently contains a `MATERIALS_4_FINALS` directory and root-level repository files. The structure below is a **proposed target layout** for organizing the application as development progresses; it is not a claim that every directory already exists.

## 2.2 Proposed target layout

```text
DELIVERY_DB/
│
├── .vscode/
│   ├── extensions.json
│   └── settings.json
│
├── database/
│   ├── mysql/
│   │   ├── 001_schema.sql
│   │   ├── 002_seed.sql
│   │   └── reset_dev.sql
│   │
│   └── mongodb/
│       ├── 001_indexes.js
│       └── 002_seed.js
│
├── docs/
│   └── database-design.md
│
├── MATERIALS_4_FINALS/
│   └── existing course materials and project references
│
├── scripts/
│   └── check_connections.py
│
├── src/
│   └── delivery_db/
│       ├── __init__.py
│       ├── main.py
│       │
│       ├── config/
│       │   ├── __init__.py
│       │   └── settings.py
│       │
│       ├── repositories/
│       │   ├── __init__.py
│       │   ├── mysql/
│       │   └── mongodb/
│       │
│       ├── services/
│       │   └── __init__.py
│       │
│       └── ui/
│           └── __init__.py
│
├── tests/
│
├── .env.example
├── .gitignore
├── DEVELOPMENT_SETUP.md
├── README.md
├── requirements.txt
└── pyproject.toml                 # Add when the Python package layout is established
```

### What belongs where?

| Location | Responsibility |
|---|---|
| `src/delivery_db/ui/` | Tkinter windows, forms, widgets, and UI event handling |
| `src/delivery_db/services/` | Business rules, validation, and application workflows |
| `src/delivery_db/repositories/mysql/` | SQL statements and MySQL persistence operations |
| `src/delivery_db/repositories/mongodb/` | MongoDB document operations and database-side queries |
| `src/delivery_db/config/` | Loading and validating local environment configuration |
| `database/mysql/` | Version-controlled relational DDL and seed scripts |
| `database/mongodb/` | Version-controlled collection/index/seed setup scripts where appropriate |
| `scripts/` | Developer utilities such as connection checks and controlled database setup tasks |
| `tests/` | Automated tests |
| `MATERIALS_4_FINALS/` | Existing course materials and reference documents; preserve these files |
| `.env.example` | Template showing the configuration keys required by the application; contains no real secrets |
| `.env` | Each teammate's local credentials and settings; **never commit this file** |
| `requirements.txt` | Exact Python dependency versions shared by the team |
| `DEVELOPMENT_SETUP.md` | This environment and setup manual |

The application will use a repository-service-UI architecture:

```text
Tkinter UI
    │
    ▼
Service layer
    │
    ├───────────────┐
    ▼               ▼
MySQL repository   MongoDB repository
    │               │
    ▼               ▼
MySQL Server       MongoDB Server
```

The UI should not contain SQL statements or PyMongo queries. The service layer coordinates application workflows. Each repository owns communication with its respective database. MySQL and MongoDB remain independent services; do not assume a normal MySQL transaction can atomically commit a write to MongoDB as well.

## 2.3 Existing relational schema reference

The uploaded practical material currently documents five relational tables:

- `Orang`
- `Tipe`
- `Sertifikat`
- `Lokasi`
- `Travel_Log`

The supplied SQL script creates the schema named `db_sertifikat_perjalanan`. It also includes a `DROP DATABASE IF EXISTS` statement. That command is destructive and must **not** be part of an automatic everyday startup process. Keep destructive reset operations separate, clearly named, and explicitly executed by a developer who understands that local data will be erased.

The final application schema may evolve. When it does, the team must agree on one canonical database name and one canonical, version-controlled initialization script. Do not let each teammate independently edit their own database schema and assume the differences will be harmless.

MongoDB's final database and collection design is a separate application design decision. This environment manual does not invent those collections. They must be selected because the application genuinely uses them, not simply created as unused rubric demonstrations.

---

# 3. Standard versions and required components

The following is the baseline checked on **20 November 2026**. Exact versions are pinned to avoid different team members silently using different major/minor releases.

| Component | Team baseline | Notes |
|---|---:|---|
| OS | Windows 11, 64-bit | All team members use Windows 11 |
| Python | **CPython 3.12.x, 3.13.x, or 3.14.x (64-bit)** | Any installed version in this tested compatibility range is acceptable; use the same minor version where practical |
| MySQL Community Server | **9.7.4 LTS** | Use the LTS track, not the Innovation track |
| MongoDB Community Server | **9.0.8** | Current Community Server release shown on the official download page |
| MySQL Connector/Python | **26.10.0** | Python package installed inside `.venv` |
| PyMongo | **4.20.1** | Python package installed inside `.venv` |
| python-dotenv | **1.2.4** | Loads local `.env` settings |

These are a coordinated project baseline, not a promise that these numbers will remain the newest versions forever. See [Version upgrade policy](#15-version-upgrade-policy) before changing them.

## 3.1 Why MySQL 9.7.4 LTS?

MySQL publishes separate **LTS** and **Innovation** release tracks. The official download page may default to an Innovation release, which is not the same thing as selecting the latest LTS series. The team is prioritizing a predictable baseline over adopting the newest feature track.

As checked on 20 November 2026, the official version-specific download page lists **MySQL Community Server 9.7.4 LTS** for Windows x64. The current MySQL 26.10.0 Innovation release is intentionally not the team's baseline.

Official links:

- [MySQL Community Server 9.7 downloads](https://dev.mysql.com/downloads/mysql/9.7.html)
- [MySQL 9.7 Windows installation manual](https://dev.mysql.com/doc/refman/9.7/en/windows-installation.html)
- [MySQL release notes for 9.7](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/)
- [MySQL explanation of LTS and Innovation tracks](https://dev.mysql.com/doc/refman/26.10/en/which-version.html)

## 3.2 Why MongoDB 9.0.8?

The MongoDB Community Server download page lists **9.0.8** as the current release as checked on 20 November 2026. Use the Windows x64 MSI package.

Official links:

- [MongoDB Community Server downloads](https://www.mongodb.com/try/download/community)
- [MongoDB Community installation documentation](https://www.mongodb.com/docs/manual/administration/install-community/)
- [MongoDB 9.0 release notes](https://www.mongodb.com/docs/manual/release-notes/9.0/)
- [Run MongoDB as a Windows service](https://www.mongodb.com/docs/manual/administration/run-mongodb-windows/)

## 3.3 Why the project accepts Python 3.12 through 3.14

The team does not need to install or manage one exact Python patch release. For this project, the accepted interpreter range is:

- CPython 3.12.x, 64-bit
- CPython 3.13.x, 64-bit
- CPython 3.14.x, 64-bit

The selected database drivers are compatible with this range: MySQL Connector/Python 26.10.0 declares support for Python 3.12, 3.13, and 3.14, while PyMongo 4.20.1 requires Python 3.11 or newer. That covers all three minor versions listed above. Keep the package versions in `requirements.txt` identical across the team.

A few practical rules matter:

1. Prefer the same Python minor version across teammates when that is easy, but do not reinstall Python solely to force everyone onto an identical patch release.
2. If teammates use different minor versions, write application code that runs on Python 3.12. Avoid syntax or standard-library features introduced only in 3.13 or 3.14.
3. Test the application on the lowest supported version (3.12) and the highest supported version (3.14) before calling the environment setup complete.
4. Python 3.15 is outside this project's agreed range until the team tests it and deliberately updates this manual.
5. Use regular CPython for Windows x64, not a free-threaded (`-freethreaded` / `t`) build or an alternative Python implementation.

Official references:

- [Python downloads for Windows](https://www.python.org/downloads/windows/)
- [Python release status and support schedule](https://www.python.org/downloads/)
- [MySQL Connector/Python 26.10.0 on PyPI](https://pypi.org/project/mysql-connector-python/26.10.0/)
- [PyMongo 4.20.1 on PyPI](https://pypi.org/project/pymongo/4.20.1/)
- [MySQL Connector/Python version compatibility](https://dev.mysql.com/doc/connector-python/en/connector-python-versions.html)

## 3.4 What to install, and what is optional?

**Required native applications:**

- MySQL Community Server 9.7.4 LTS.
- MongoDB Community Server 9.0.8.
- A regular CPython 3.12.x, 3.13.x, or 3.14.x installation (use one that is already installed if it is in range).
- Git for Windows.
- Visual Studio Code.

**Required VS Code extensions:**

- [Python extension by Microsoft](https://marketplace.visualstudio.com/items?itemName=ms-python.python).
- [Pylance by Microsoft](https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance) for language analysis and IntelliSense.

**Optional database interfaces:**

- [MySQL Workbench](https://dev.mysql.com/downloads/workbench/) — convenient graphical SQL client, but not required by Python.
- [MongoDB Compass](https://www.mongodb.com/try/download/compass) — convenient graphical document browser, but not required by Python.
- [MongoDB Shell (`mongosh`)](https://www.mongodb.com/try/download/shell) — useful for terminal diagnostics; it is distributed separately from MongoDB Server.

Do not install MySQL Router, MySQL Cluster, MongoDB Enterprise, or MongoDB Atlas components for this local coursework setup. They are outside the project's requirements.

---

# 4. Audit your existing Windows installation

**Do this before uninstalling, upgrading, or reinstalling anything.** Some teammates already have MySQL and MongoDB installed, possibly with different server versions, service names, ports, or installation methods.

The purpose of this audit is to identify what is actually installed and running. A GUI application opening successfully does not prove that the corresponding database server is installed or running.

## 4.1 Open PowerShell

Open Windows Terminal or PowerShell. The first inspection commands do not require Administrator privileges.

## 4.2 Check installed Python versions

The project does not require a separate Python version manager. First check which Python interpreters are already installed:

```powershell
py --list-paths
```

On systems with the older Windows Python Launcher, this equivalent command also works:

```powershell
py -0p
```

Check the supported minor versions individually:

```powershell
py -3.12 --version
py -3.13 --version
py -3.14 --version
```

A command may report that a version is not installed; that is fine as long as at least one supported version is available. The project can use any one of Python 3.12.x–3.14.x. Do not select Python 3.15 or an older version for this shared environment unless the team deliberately changes the compatibility policy.

If the `py` command is unavailable, check the default Python command and its path:

```powershell
python --version
where.exe python
```

When a supported Python version is already installed, keep using it. Do not uninstall, replace, or upgrade unrelated global Python installations merely for this project. If no supported version exists, install a regular Windows x64 CPython release from the official [Python for Windows downloads page](https://www.python.org/downloads/windows/).

## 4.3 Check MySQL executables

```powershell
where.exe mysql
where.exe mysqld
mysql --version
mysqld --version
```

Interpretation:

- `mysql --version` reports the version of the MySQL command-line **client** executable.
- `mysqld --version` reports the version of the server executable found through `PATH`.
- Neither command alone proves which server instance is currently running.
- If `where.exe` cannot find an executable, it may simply not be in `PATH`. Check Windows Services and the installation directory before concluding that MySQL is absent.

## 4.4 Check MongoDB executables

```powershell
where.exe mongod
where.exe mongosh
mongod --version
mongosh --version
```

Interpretation:

- `mongod --version` reports the installed MongoDB server executable's version.
- `mongosh --version` reports the shell client version, not the server version.
- `mongosh` is optional and is installed separately from the MongoDB server.

## 4.5 Check whether the agreed project ports are available

The project port assignments are:

| Service | Project port |
|---|---:|
| MySQL | `13306` |
| MongoDB | `37017` |

Run these checks before installation or reconfiguration:

```powershell
Get-NetTCPConnection -State Listen -LocalPort 13306,37017 -ErrorAction SilentlyContinue |
    Select-Object LocalAddress, LocalPort, OwningProcess

netsh interface ipv4 show excludedportrange protocol=tcp
netsh interface ipv6 show excludedportrange protocol=tcp
netsh interface ipv4 show dynamicportrange protocol=tcp
```

The first command should return no listener for either port. If it returns a row, identify the owning process before proceeding:

```powershell
Get-Process -Id <PROCESS_ID>
```

Replace `<PROCESS_ID>` with the returned numeric process ID. Also verify that neither port falls inside a Windows excluded TCP range. The dynamic port range is normally used for outbound ephemeral connections; the project ports are deliberately far below the usual dynamic range, but the actual range and exclusions must be checked on each computer.

These checks establish that the ports appear available at setup time; they cannot guarantee that another application will not claim them later. Windows and installed software can reserve ports dynamically. Do not alter the Windows dynamic port range or remove excluded ranges to force the project ports to work.

## 4.6 Inspect installed Windows services

Run:

```powershell
Get-CimInstance Win32_Service |
    Where-Object {
        $_.Name -match 'mysql|mongo' -or
        $_.DisplayName -match 'mysql|mongo'
    } |
    Select-Object Name, DisplayName, State, StartMode, PathName |
    Format-Table -AutoSize
```

This is one of the most useful checks. It reveals:

- The actual service name used by Windows.
- Whether the service is running or stopped.
- Whether it starts automatically or manually.
- The executable path used by that service.

The project will standardize on these service names for a clean installation:

| Service | Standard Windows service name |
|---|---|
| MySQL 9.7 | `MySQL97` |
| MongoDB 9.0 | `MongoDB` |

An existing service might instead be named `MySQL`, `MySQL80`, `MySQL84`, or something chosen during installation. Record the existing name. Do not assume a service is the correct version just because its name contains `MySQL`.

## 4.7 Check the actual running MySQL server version

If the MySQL service is running and the MySQL client is available, execute:

```powershell
mysql -h 127.0.0.1 -P 13306 -u root -p -N -e "SELECT VERSION(), @@port, @@hostname, @@bind_address;"
```

Enter the MySQL root password when prompted. This query reports information from the server that accepted the connection. This is more authoritative than inspecting the local client executable alone.

If the server uses another port, substitute the actual port temporarily for diagnosis. The final team configuration must use port `13306`.

## 4.8 Check the actual running MongoDB server version

If `mongosh` is installed and the service is running, execute:

```powershell
mongosh "mongodb://127.0.0.1:37017" --quiet --eval "db.adminCommand({ buildInfo: 1 }).version"
```

This asks the running MongoDB instance for its server build version. It is different from merely running `mongod --version`, which inspects an executable on disk.

## 4.9 Decide whether to keep, repair, or replace the installation

Use this decision table:

| Audit result | Action |
|---|---|
| Correct server version, correct port, correct service, server starts successfully | Keep it; verify its configuration in the relevant database section below |
| Correct server version and port, but the Windows service has a different name | You may keep the working installation. Record its exact service name and substitute it wherever this manual uses `MySQL97` or `MongoDB` in service-control commands. Service names are local Windows administration details; the Python connection endpoints remain the standardized host and port. New installations should use the team service names. |
| Correct server version, but `PATH` does not contain the executable | The server may still be usable; use the service and Python connection checks. Add command-line tools to `PATH` only if needed |
| Correct server version, but service is stopped | Configure/start the existing Windows service |
| Wrong server version | Back up any data that matters, then follow the official upgrade/reinstallation procedure to reach the team baseline |
| Multiple old server services exist | Identify their executable paths and ports. Stop obsolete instances before installing or starting the project instance |
| Port `13306` or `37017` is occupied by another process | Identify that process before changing or terminating anything |
| Only Workbench or Compass is installed, without the server | Install the corresponding Community Server |

**Important upgrade warning:** do not delete a database data directory to fix a version mismatch. MySQL data directories must be upgraded through supported version paths; do not assume an arbitrary old version can be opened directly by MySQL 9.7. Back up data first and consult the official upgrade documentation. MongoDB data files also must not be treated as disposable installer leftovers.

---

# 5. Install and configure MySQL Community Server

## 5.1 Download the agreed MySQL version

Open the official version-specific page:

<https://dev.mysql.com/downloads/mysql/9.7.html>

Select:

| Download setting | Required selection |
|---|---|
| Product | MySQL Community Server |
| Version | 9.7.4 LTS |
| Operating system | Microsoft Windows |
| Architecture | Windows x86, 64-bit |
| Package | MSI Installer |

The expected installer name is similar to:

```text
mysql-9.7.4-winx64.msi
```

Use the MSI installer, not the ZIP archive, for this team setup. The MSI is the simplest standardized Windows installation route and bundles MySQL Configurator.

### Multiple MySQL versions on the same computer

It is possible to keep MySQL LTS and Innovation installations side by side, but they must be configured as genuinely separate server instances. Each instance needs its own Windows service name, data directory, configuration file, and TCP port. Never point two MySQL server versions at the same data directory, and never configure both instances to listen on `13306`.

For this project, the team-standard LTS instance must listen on `127.0.0.1:13306`. An existing MySQL instance used by another project can remain on its existing port (for example, `3306`) if it is configured separately. If the Innovation installation is the one selected for this project instead, it still has to be the exact team-agreed server version and listen on `13306`; do not let teammates independently choose LTS or Innovation. The version baseline elsewhere in this manual is MySQL 9.7.4 LTS, so that is the expected project instance.

Before installing a second instance, inspect all existing MySQL services and their `PathName`, configuration file, data directory, and port. Give the new instance a distinct service name and data directory. If you are not comfortable identifying these details, do not install a second instance until the existing installation has been backed up and reviewed.

Read the official [MySQL 9.7 Windows installation documentation](https://dev.mysql.com/doc/refman/9.7/en/windows-installation.html) if the installer screens differ from those described here.

## 5.2 Install the Microsoft Visual C++ runtime prerequisite

MySQL 9.7 for Windows requires the Microsoft Visual C++ 2019 Redistributable runtime. If it is not already installed, install the current supported x64 redistributable from Microsoft's official page:

<https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist>

Download and install the **x64** package. Do not download runtime DLL files from third-party websites.

## 5.3 Run the MySQL MSI

1. Locate the downloaded `mysql-9.7.4-winx64.msi` file.
2. Run the installer. Use an Administrator account if Windows requests elevated permissions.
3. Follow the installer prompts and accept the license terms.
4. Use the normal/default installation location unless the team has a specific reason to change it.
5. The standard MSI installation directory is:

   ```text
   C:\Program Files\MySQL\MySQL Server 9.7\
   ```

6. Complete the server installation.
7. When prompted, launch **MySQL Configurator**. Do not skip the server configuration stage: MySQL Server is not ready to run until it has been configured.

The MSI and Configurator process is documented in the [official MySQL Windows installation manual](https://dev.mysql.com/doc/refman/9.7/en/windows-installation.html) and [MySQL Configurator guide](https://dev.mysql.com/doc/refman/9.7/en/mysql-configurator.html).

## 5.4 Configure MySQL with MySQL Configurator

Configure the following values consistently.

### A. Server configuration type

Choose:

```text
Development
```

This is a developer workstation, not a dedicated database server. The Development profile uses less memory than Server or Dedicated profiles.

### B. Network connectivity

Choose:

| Setting | Team value |
|---|---|
| TCP/IP | Enabled |
| Classic MySQL port | `13306` |
| X Protocol port | Leave the default; the application does not use it |
| Open Windows Firewall port for network access | **Unchecked** |
| Named Pipe | Disabled unless independently required |
| Shared Memory | Disabled unless independently required |

The MySQL Configurator may select the firewall option by default. **Turn it off** for this local-only project. Python connects to the database on the same machine through `127.0.0.1`; no inbound LAN access is needed.

If port `13306` is already occupied, stop and identify the existing process/service. Do not silently assign different ports to different teammates. The goal is one agreed port.

### C. Authentication

Use the current recommended strong password authentication option offered by the Configurator. Set a strong, unique password for the MySQL `root` administrator account.

- Do not use a blank password.
- Do not share the root password in GitHub, group chat, source files, or screenshots.
- Do not use the root account as the Python application's everyday database account.

### D. Optional database accounts

Skip the optional predefined-role account creation for now. The project will create a restricted application account after the database/schema name is finalized.

### E. Windows service

Configure MySQL as a Windows service.

| Setting | Team value |
|---|---|
| Configure MySQL as a Windows service | Enabled |
| Windows service name | `MySQL97` |
| Start at system startup | Enabled / Automatic |
| Run service as | Standard System Account / Network Service |

The service name is deliberately standardized so that all teammates can use the same start/stop commands. If an older MySQL service already occupies that name, investigate the existing installation before proceeding; do not delete services blindly.

### F. Apply configuration

1. Review the settings.
2. Click the action to apply/execute the configuration.
3. Wait for all configuration steps to complete successfully.
4. Confirm that the MySQL service starts.
5. Save or note the root password securely for local use.

## 5.5 Restrict MySQL to local connections

The application uses `127.0.0.1`, so the project does not need MySQL to accept connections from other computers.

Inspect the active bind address from the MySQL client:

```powershell
mysql -h 127.0.0.1 -P 13306 -u root -p -e "SHOW VARIABLES LIKE 'bind_address';"
```

Check both the port and bind address:

```sql
SHOW VARIABLES LIKE 'port';
SHOW VARIABLES LIKE 'bind_address';
```

The project instance must report port `13306` and must accept local connections through `127.0.0.1`. If you are retaining an existing MySQL service that is not already configured this way, locate that service's active option file (`my.ini`) and edit the existing `[mysqld]` section:

```ini
[mysqld]
port=13306
bind-address=127.0.0.1
```

Do not add a duplicate `[mysqld]` section. Do not make this change to another MySQL instance that is serving a different project; configure only the designated project instance to use port `13306`. Edit the existing section rather than creating a second one. The option file is commonly under the MySQL configuration/data directory in `C:\ProgramData\MySQL\`, but use the actual file path configured on the machine.

After changing the option file, restart the service from an elevated PowerShell window:

```powershell
Restart-Service -Name MySQL97
```

Verify the service and query the server again. If the server does not start after an edit, inspect the MySQL error log and restore the last valid configuration rather than repeatedly changing random options.

## 5.6 Verify MySQL service and server

Check the service (replace `MySQL97` with the actual service name recorded during the audit if you kept an existing installation):

```powershell
Get-Service -Name MySQL97
```

Expected status:

```text
Status : Running
```

Connect using the MySQL client:

```powershell
mysql -h 127.0.0.1 -P 13306 -u root -p
```

At the MySQL prompt, run:

```sql
SELECT VERSION();
SELECT @@port;
SELECT @@hostname;
SHOW VARIABLES LIKE 'bind_address';
```

Expected results:

- `VERSION()` reports `9.7.4` (or the agreed 9.7.4 server build).
- `@@port` reports `13306`.
- The server is reachable through `127.0.0.1`.
- `bind_address` is restricted to loopback.

Exit the MySQL client with:

```sql
exit;
```

## 5.7 Optional management tools

Workbench is optional. Install it only if you prefer a graphical SQL interface:

<https://dev.mysql.com/downloads/workbench/>

Connect Workbench to the local server using:

```text
Hostname: 127.0.0.1
Port:     13306
Username: root (for administration only)
```

Workbench is not the MySQL server and is not needed for Python connectivity. If a Workbench version has compatibility warnings with the server release, use the `mysql` command-line client and the Python driver for the actual project work.

---

# 6. Install and configure MongoDB Community Server

## 6.1 Download MongoDB Community Server

Open the official download page:

<https://www.mongodb.com/try/download/community>

Select:

| Download setting | Required selection |
|---|---|
| Edition | MongoDB Community Server |
| Version | 9.0.8 |
| Platform | Windows x64 |
| Package | MSI |

Download the Community Server MSI. Do not select MongoDB Enterprise Server or a MongoDB Atlas cloud deployment.

Official installation guidance:

<https://www.mongodb.com/docs/manual/administration/install-community-windows/>

## 6.2 Run the MongoDB MSI installer

1. Locate the downloaded MongoDB Community Server `.msi` file.
2. Run it and accept the license terms.
3. Choose **Complete** if you want the standard server installation. A Custom installation is also acceptable, but it must include the MongoDB Server binary and service configuration.
4. On the Service Configuration page, enable **Install MongoD as a Service**.
5. Use the following service settings:

   | Setting | Team value |
   |---|---|
   | Install MongoD as a Service | Enabled |
   | Service name | `MongoDB` |
   | Service account | Network Service / default service account |
   | Data directory | `C:\ProgramData\MongoDB\data` |
   | Log directory | `C:\ProgramData\MongoDB\log` |

6. Keep the service enabled to start automatically with Windows.
7. Compass may be installed as an optional convenience. It is not required by Python.
8. Complete the installer.

If you use a different data/log directory because the machine already has a working installation, record that path and verify that the Windows service account can read the configuration and write to both directories. Do not move or delete an existing MongoDB data directory merely to match the example path.

## 6.3 Check MongoDB configuration

The Windows MSI normally creates a configuration file at a path similar to:

```text
C:\Program Files\MongoDB\Server\9.0\bin\mongod.cfg
```

The actual path depends on the installation directory. Open the configuration file in a text editor with Administrator privileges if it needs to be inspected or modified.

The important settings for this project are equivalent to:

```yaml
storage:
  dbPath: C:\ProgramData\MongoDB\data

systemLog:
  destination: file
  path: C:\ProgramData\MongoDB\log\mongod.log
  logAppend: true

net:
  port: 37017
  bindIp: 127.0.0.1
```

**Keep the configuration and installer paths consistent.** If the installer configured a different data or log directory, do not paste the example over it without first creating the target directories and assigning the correct permissions to the service account.

The `bindIp: 127.0.0.1` setting keeps the server local to the machine. Do not change it to `0.0.0.0` for this project. Do not open port `37017` in Windows Firewall.

The official MongoDB documentation explains the Windows configuration file, data directory permissions, and local bind address in [Run MongoDB as a Windows Service](https://www.mongodb.com/docs/manual/administration/run-mongodb-windows/).

## 6.4 Start and verify MongoDB

Open PowerShell. If necessary, run it as Administrator for service-control operations.

```powershell
Get-Service -Name MongoDB
Start-Service -Name MongoDB
Get-Service -Name MongoDB
```

The service should report `Running`.

If `mongosh` is installed, verify that the running server accepts connections:

```powershell
mongosh "mongodb://127.0.0.1:37017" --quiet --eval "db.adminCommand({ ping: 1 })"
```

Expected response includes:

```javascript
{ ok: 1 }
```

Check the actual running server version:

```powershell
mongosh "mongodb://127.0.0.1:37017" --quiet --eval "db.adminCommand({ buildInfo: 1 }).version"
```

Expected version: `9.0.8`.

## 6.5 Install optional MongoDB Shell (`mongosh`)

MongoDB Shell is a separate product from MongoDB Server. If `mongosh` was not installed or is not found by PowerShell, download it from the official page:

<https://www.mongodb.com/try/download/shell>

Choose Windows x64 and install it. Open a new terminal and verify:

```powershell
mongosh --version
```

The shell version does not have to be identical to the server version; the server version is the one that must match the team baseline.

## 6.6 Optional MongoDB Compass

MongoDB Compass is a GUI client and can be downloaded from:

<https://www.mongodb.com/try/download/compass>

Use this connection string for the local project server:

```text
mongodb://127.0.0.1:37017/
```

Compass is optional. Installing or updating Compass does not install or update `mongod`.

## 6.7 Local authentication note

This manual's basic classroom setup assumes a local-only MongoDB instance bound to `127.0.0.1`, using the default local development authentication configuration. This is not a production deployment. Do not expose the server to a network or store sensitive real-world records in this development instance.

If the team later enables MongoDB access control, the connection URI and user-creation procedure must be updated together in the setup manual and `.env.example`. Do not let individual teammates invent incompatible authentication configurations.

---

# 7. Start and verify both database services

Both database servers are configured as Windows services. The service is the background process that keeps the database engine running. The Python application connects to the running service; it does not launch `mysqld.exe` or `mongod.exe` itself.

## 7.1 Recommended startup behavior

For this team setup, both services should use the **Automatic** startup type so that Windows starts them during boot:

- `MySQL97`
- `MongoDB`

To set the startup type, open PowerShell as Administrator and run:

```powershell
Set-Service -Name MySQL97 -StartupType Automatic
Set-Service -Name MongoDB -StartupType Automatic
```

This is a one-time machine configuration. It means the databases are normally already running after Windows starts. You do not need to reinstall or manually launch the server binaries before every run of the Python application.

## 7.2 Start the services manually when they are stopped

Open PowerShell. If Windows reports access denied, reopen it as Administrator.

```powershell
Start-Service -Name MySQL97
Start-Service -Name MongoDB
```

Check the result:

```powershell
Get-CimInstance Win32_Service |
    Where-Object { $_.Name -in @('MySQL97', 'MongoDB') } |
    Select-Object Name, State, StartMode |
    Format-Table -AutoSize
```

Expected state:

```text
Name      State    StartMode
----      -----    ---------
MySQL97   Running  Auto
MongoDB   Running  Auto
```

If you retained an existing installation with a different service name, replace the names in this command with the recorded service names.

## 7.3 Verify the TCP ports

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 13306
Test-NetConnection -ComputerName 127.0.0.1 -Port 37017
```

Look for:

```text
TcpTestSucceeded : True
```

A successful TCP test proves that something is listening on the port. It does not by itself prove the database version, user authentication, schema, or Python driver is correct. Those are verified separately.

## 7.4 One-command service check before application startup

Use this PowerShell snippet at the beginning of a development session. It assumes the standard service names. If you kept an existing installation with a different service name, replace the corresponding name in `$requiredServices` with the name recorded in Section 4:

```powershell
$requiredServices = @('MySQL97', 'MongoDB')

foreach ($serviceName in $requiredServices) {
    $service = Get-Service -Name $serviceName -ErrorAction Stop

    if ($service.Status -ne 'Running') {
        Write-Host "Starting $serviceName ..."
        Start-Service -Name $serviceName
        $service = Get-Service -Name $serviceName
    }

    if ($service.Status -ne 'Running') {
        throw "The required service '$serviceName' is not running."
    }

    Write-Host "$serviceName is running."
}

Test-NetConnection -ComputerName 127.0.0.1 -Port 13306
Test-NetConnection -ComputerName 127.0.0.1 -Port 37017
```

This command does not reset, create, or delete any database data. It only makes sure both Windows services are running and tests the local TCP endpoints.

## 7.5 Stop services when finished (optional)

The services may remain running in the background. If you want to stop them after work, close the application first, then run PowerShell as Administrator:

```powershell
Stop-Service -Name MySQL97
Stop-Service -Name MongoDB
```

Do not stop a database service while the application is actively using it or while a database operation is being performed.

---

# 8. Configure the Python project environment

## 8.1 Use an existing supported CPython installation

This project does not require a separate Python version manager or runtime-management tool. Each teammate uses a regular CPython installation that is already available on their Windows 11 computer, provided it is one of the supported 64-bit minor versions: Python 3.12.x, 3.13.x, or 3.14.x.

A virtual environment (`.venv`) is still recommended and should be created separately on every teammate's computer. It isolates the project's Python packages without replacing the global interpreter or modifying packages used by other projects. The `.venv` directory is generated locally and must not be committed to Git or copied from one computer to another.

## 8.2 Clone the repository

If Git is not installed, download it from:

<https://git-scm.com/downloads/win>

Verify:

```powershell
git --version
```

Choose a workspace location, for example:

```powershell
New-Item -ItemType Directory -Force C:\Projects | Out-Null
Set-Location C:\Projects
```

Clone the repository:

```powershell
git clone https://github.com/smatthews75-hub/DELIVERY_DB.git
Set-Location .\DELIVERY_DB
```

Check the working tree:

```powershell
git status
```

If the repository is already cloned, simply change to its root directory and pull the team's latest changes when appropriate.

## 8.3 Choose one installed Python version

List the installed interpreters:

```powershell
py --list-paths
```

Select one supported version. For example, to use Python 3.12:

```powershell
py -3.12 --version
```

Or, if that is what is installed, select Python 3.13 or 3.14:

```powershell
py -3.13 --version
py -3.14 --version
```

Use the same selected minor version consistently when recreating the environment. If a teammate has more than one supported version, choose the one the team has agreed to test on that machine. For maximum compatibility, all application code should continue to run on Python 3.12.

If `py` is unavailable but `python --version` reports a supported version, you can use `python` instead of `py -3.xx` in the commands below. If `python` resolves to the wrong interpreter, use the full path to the intended `python.exe` shown by `py --list-paths`.

## 8.4 Create the project's virtual environment

Run the command for the version selected on your computer. Use **only one** of these examples:

```powershell
# Choose this if Python 3.12 is installed
py -3.12 -m venv .venv

# Or choose this if Python 3.13 is installed
# py -3.13 -m venv .venv

# Or choose this if Python 3.14 is installed
# py -3.14 -m venv .venv
```

The resulting project directory will look like this:

```text
DELIVERY_DB/
├── .venv/                    # Local virtual environment; do not commit
│   ├── Scripts/
│   ├── Lib/
│   └── pyvenv.cfg
├── requirements.txt
└── ...
```

The virtual environment uses the selected installed Python interpreter as its base. It does not include a completely independent copy of Python. This is expected behavior for `venv` and is sufficient for this project.

If you later decide to change the Python version used by this project, delete the existing `.venv` directory and recreate it with the new interpreter. Do not try to convert an existing virtual environment from one Python minor version to another in place.

## 8.5 Activate and verify the environment

In PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

Or, if permitted by local policy, allow activation only for the current PowerShell process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Verify the interpreter path and version:

```powershell
python -c "import platform, sys; print(sys.executable); print(sys.version); print(platform.architecture())"
```

Confirm all of the following:

- `sys.executable` points to `DELIVERY_DB\.venv\Scripts\python.exe`.
- Python reports a version from 3.12.x through 3.14.x.
- Architecture reports 64-bit.

You can enforce the project's allowed minor-version range with this check:

```powershell
python -c "import sys; assert (3, 12) <= sys.version_info[:2] <= (3, 14), f'Unsupported Python: {sys.version}'; print('Supported Python:', sys.version)"
```

## 8.6 Verify Tkinter

Tkinter is part of the standard Windows CPython distribution when the Tcl/Tk component is included. It is not installed through `pip`.

Run:

```powershell
python -m tkinter
```

A small Tk test window should appear. Close it after confirming that it opens. If the module is missing, repair or modify that Python installation to include Tcl/Tk, or select another installed Python version in the supported range that includes Tkinter. Do not attempt to install Tkinter using `pip`.

Reference: [Python documentation — `tkinter`](https://docs.python.org/3/library/tkinter.html).

## 8.7 Configure VS Code to use `.venv`

1. Open VS Code and choose **File → Open Folder**.
2. Open the `DELIVERY_DB` repository root.
3. Install the Microsoft Python extension and Pylance if they are not already installed.
4. Open the Command Palette with `Ctrl+Shift+P`.
5. Run **Python: Select Interpreter**.
6. Select `DELIVERY_DB\.venv\Scripts\python.exe`.
7. Open a new integrated terminal and verify the environment.

Run:

```powershell
python -c "import sys; print(sys.executable); print(sys.version)"
```

The printed executable must be inside the repository's `.venv` directory. VS Code must not use a teammate's unrelated global interpreter when the project virtual environment exists.

Reference: [VS Code Python environments](https://code.visualstudio.com/docs/python/environments).

# 9. Install and pin Python packages

## 9.1 Packages used by this project

The minimum Python package set for database connectivity is:

| Package | Purpose | Why it is used |
|---|---|---|
| `mysql-connector-python` | MySQL driver | Opens MySQL connections, executes SQL, and retrieves results |
| `pymongo` | MongoDB driver | Connects to MongoDB and performs document operations |
| `python-dotenv` | Local configuration loader | Loads environment variables from a local `.env` file |

Tkinter is included with the standard Windows Python distribution. It is **not** installed through `requirements.txt`.

The selected package versions are:

```text
mysql-connector-python==26.10.0
pymongo==4.20.1
python-dotenv==1.2.4
```

Official package references:

- [MySQL Connector/Python on PyPI](https://pypi.org/project/mysql-connector-python/)
- [PyMongo on PyPI](https://pypi.org/project/pymongo/)
- [python-dotenv on PyPI](https://pypi.org/project/python-dotenv/)

## 9.2 Create or update `requirements.txt`

At the repository root, create `requirements.txt` with exactly:

```text
mysql-connector-python==26.10.0
pymongo==4.20.1
python-dotenv==1.2.4
```

Version pins use `==` intentionally. Avoid using unbounded entries such as `pymongo`, `mysql-connector-python>=9`, or `python-dotenv>=1` in the team's shared dependency file. A broad version range can install different releases on different teammates' machines.

## 9.3 Install packages inside the active virtual environment

First activate `.venv` and verify that the intended interpreter is active:

```powershell
.\.venv\Scripts\Activate.ps1
python -c "import sys; print(sys.executable); print(sys.version)"
```

Install the shared package pins:

```powershell
python -m pip install -r requirements.txt
```

Using `python -m pip` ensures pip is run through the `python` interpreter currently selected in the active virtual environment. Do not use a bare `pip` command when unsure which interpreter it belongs to.

Verify installed packages and dependency consistency:

```powershell
python -m pip show mysql-connector-python pymongo python-dotenv
python -m pip check
```

`python -m pip check` should report no broken package requirements.

## 9.4 Team dependency rules

- Install project packages only while `.venv` is active.
- Do not install the application's runtime dependencies globally.
- Do not update packages casually on only one teammate's machine and then forget to update the shared dependency file.
- When adding a package, agree on its version, update `requirements.txt`, test the application, and commit the dependency-file change.
- If the team later adds dependencies with platform-specific or transitive requirements, maintain a fully resolved lock file as well. The pinned `requirements.txt` is the shared installation contract; a lock file can further capture the resolved dependency graph.

---

# 10. Configure local connection settings

The database servers run locally, but their passwords and local machine configuration should not be hardcoded into Python source code.

Use a committed `.env.example` as a template and a private, uncommitted `.env` file for actual local settings.

## 10.1 Create `.env.example`

Create this file at the repository root:

```dotenv
# MySQL local development connection
MYSQL_HOST=127.0.0.1
MYSQL_PORT=13306
MYSQL_DATABASE=db_sertifikat_perjalanan
MYSQL_USER=delivery_app
MYSQL_PASSWORD=replace_with_your_own_local_password

# MongoDB local development connection
MONGO_URI=mongodb://127.0.0.1:37017/
MONGO_DATABASE=db_sertifikat_perjalanan
```

The MySQL database name above matches the name in the existing supplied SQL script. If the team later agrees on a different canonical schema name, update the SQL initialization scripts and this template together.

The MongoDB database name is a local project default. MongoDB creates a database/collection when data is first written; simply selecting a database in a client does not necessarily create it on disk.

## 10.2 Create your private `.env`

Copy the example file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the MySQL password with the password you created for your local `delivery_app` account. Do not commit your `.env` file.

Each teammate may have a different local password. The shared configuration **keys**, host, port, and database names should be consistent; passwords remain private to each machine.

## 10.3 Ensure `.env` is ignored by Git

The repository's `.gitignore` should contain at least:

```gitignore
# Project-local Python virtual environment
.venv/

# Python generated files
__pycache__/
*.py[cod]

# Local secrets
.env
.env.*
!.env.example

# Test and tool caches
.pytest_cache/
.mypy_cache/
.ruff_cache/

# Local editor/OS files
.DS_Store
Thumbs.db
```

If `.env` was accidentally committed in the past, adding it to `.gitignore` is not enough to remove it from Git history. Treat the password as exposed, rotate it, and coordinate repository cleanup.

## 10.4 Create a restricted MySQL application account

The Python application must not connect as MySQL `root`. Use the MySQL administrator account only for administrative tasks such as creating the schema or users.

Connect as root:

```powershell
mysql -h 127.0.0.1 -P 13306 -u root -p
```

After the team confirms the canonical database name, create the database if it does not yet exist. With the current supplied SQL materials, the name is `db_sertifikat_perjalanan`:

```sql
CREATE DATABASE IF NOT EXISTS db_sertifikat_perjalanan
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;
```

Create a local application account. Replace the example password with a strong, unique password and use the same value in your own `.env` file:

```sql
CREATE USER IF NOT EXISTS 'delivery_app'@'127.0.0.1'
    IDENTIFIED BY 'REPLACE_WITH_A_UNIQUE_LOCAL_PASSWORD';

GRANT SELECT, INSERT, UPDATE, DELETE
    ON db_sertifikat_perjalanan.*
    TO 'delivery_app'@'127.0.0.1';
```

This runtime account receives ordinary CRUD permissions on the project schema only. It does not receive global administrator privileges. If the application later needs to perform schema migrations, design a separate development/admin workflow rather than granting global privileges to the runtime account.

Check the account:

```sql
SHOW GRANTS FOR 'delivery_app'@'127.0.0.1';
```

Exit:

```sql
exit;
```

**Important:** the existing practice SQL file starts by dropping and recreating its database. Do not run that destructive script as part of normal application startup. Schema creation/reset should be a deliberate database-maintenance operation using an administrator connection, not an action performed automatically whenever the GUI opens.

## 10.5 MongoDB local connection URI

With the local-only, unauthenticated development configuration described in Section 6, use:

```text
mongodb://127.0.0.1:37017/
```

If the team later enables MongoDB authentication, update this URI and all account-creation/configuration instructions in one coordinated change. Do not paste passwords into source code or into a committed `.env.example` file.

---

# 11. Verify Python connectivity to both databases

This section verifies the full connection path:

```text
Python interpreter in .venv
        │
        ├── mysql-connector-python ──> MySQL Server on 127.0.0.1:13306
        │
        └── pymongo ────────────────> MongoDB Server on 127.0.0.1:37017
```

## 11.1 Create a connection smoke-test script

Create:

```text
scripts/check_connections.py
```

Use the following code for this setup check. It is not the application's repository implementation; it is a small diagnostic script to confirm that the environment and both database drivers can connect successfully.

```python
from pathlib import Path
import os

import mysql.connector
from dotenv import load_dotenv
from pymongo import MongoClient


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


def check_mysql() -> None:
    connection = mysql.connector.connect(
        host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
        port=int(os.environ.get("MYSQL_PORT", "13306")),
        database=os.environ["MYSQL_DATABASE"],
        user=os.environ["MYSQL_USER"],
        password=os.environ["MYSQL_PASSWORD"],
        connection_timeout=5,
    )

    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT VERSION(), DATABASE()")
            version, database_name = cursor.fetchone()
            print(f"MySQL connected: server={version}, database={database_name}")
    finally:
        connection.close()


def check_mongodb() -> None:
    client = MongoClient(
        os.environ.get("MONGO_URI", "mongodb://127.0.0.1:37017/"),
        serverSelectionTimeoutMS=5000,
    )

    try:
        client.admin.command("ping")
        version = client.admin.command("buildInfo")["version"]
        database_name = os.environ["MONGO_DATABASE"]
        print(f"MongoDB connected: server={version}, database={database_name}")
    finally:
        client.close()


def main() -> None:
    check_mysql()
    check_mongodb()
    print("Both database connection checks passed.")


if __name__ == "__main__":
    main()
```

## 11.2 Run the smoke test

Before running the script:

1. Confirm both Windows services are running (Section 7).
2. Confirm `.venv` is active.
3. Confirm `.env` exists and contains the correct local MySQL password.
4. Run the script from the repository root:

```powershell
python scripts/check_connections.py
```

Expected output will resemble:

```text
MySQL connected: server=9.7.4, database=db_sertifikat_perjalanan
MongoDB connected: server=9.0.8, database=db_sertifikat_perjalanan
Both database connection checks passed.
```

The exact version string may include additional build information. What matters is that MySQL reports the agreed 9.7.4 server release, MongoDB reports 9.0.8, and both checks complete without an exception.

The check intentionally performs no inserts, updates, or deletes. It should not create application tables or MongoDB collections.

---

# 12. Everyday development startup procedure

After the initial setup has been completed, teammates should use the following procedure whenever they begin working on the project.

## 12.1 Open the project

1. Start Windows.
2. Open PowerShell or the VS Code integrated terminal.
3. Change to the repository root.
4. Open the folder in VS Code.

Example:

```powershell
cd C:\Projects\DELIVERY_DB
code .
```

## 12.2 Synchronize Git changes

Before changing source files:

```powershell
git status
git pull
```

If there are local modifications, commit or otherwise safely preserve them before pulling. Follow the team's agreed branching and pull-request workflow.

## 12.3 Make sure both database services are running

```powershell
Get-Service -Name MySQL97, MongoDB
```

If either service is stopped:

```powershell
Start-Service -Name MySQL97
Start-Service -Name MongoDB
```

These commands assume the standard service names from a clean installation. Teammates who retained compatible existing installations with different service names should use the names recorded during the initial audit.

If Windows denies permission, use an elevated PowerShell window or ask the machine administrator to grant the appropriate service-control permissions.

## 12.4 Activate `.venv`

```powershell
.\.venv\Scripts\Activate.ps1
```

Check the interpreter:

```powershell
python --version
python -c "import sys; print(sys.executable)"
```

## 12.5 Run the connection smoke test when necessary

```powershell
python scripts/check_connections.py
```

Run it after initial setup, after changing database configuration, after changing the `.env` file, or whenever a connection problem is suspected.

## 12.6 Launch the application

The final application entry point and launch command should be added to the root `README.md` when the team settles the package structure and implements the application entry point. Do not invent a second launch method on each teammate's machine.

When the agreed `src/delivery_db/main.py` package structure and packaging metadata are in place, the team can standardize on a module launch command such as:

```powershell
python -m delivery_db.main
```

This command assumes the application package has been installed into `.venv` (for example, as an editable local package) or otherwise made importable. Until that packaging step exists, use the actual entry point agreed by the team and document it in `README.md`.

## 12.7 Close the application

Close the Tkinter application normally. Do not terminate MySQL or MongoDB just because the GUI has closed; the services can remain running for the rest of the Windows session.

---

# 13. Git, VS Code, and team collaboration rules

## 13.1 Commit shared configuration, not machine-specific data

Commit these kinds of files:

- Python source code.
- `requirements.txt` and, if adopted, a resolved lock file.
- `.env.example` with placeholder values only.
- SQL schema, seed, and migration scripts.
- MongoDB setup/index/seed scripts.
- Documentation, including this manual.
- Shared `.vscode` configuration that is useful to all teammates.

Do not commit:

- `.venv/`.
- `.env` or actual passwords.
- Database data directories.
- MySQL `my.ini` containing machine-specific paths or secrets.
- MongoDB `mongod.cfg` if it contains machine-specific paths or secrets.
- Temporary database dumps containing private data.
- Python cache files or editor temporary files.

## 13.2 Standardize `.vscode` settings

The team may commit a shared `.vscode/settings.json` containing a project interpreter hint and safe editor defaults. For example:

```json
{
    "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
    "python.terminal.activateEnvironment": true,
    "files.exclude": {
        "**/__pycache__": true,
        "**/*.pyc": true
    }
}
```

VS Code still needs the Python extension. Each teammate must verify the selected interpreter in the status bar or by printing `sys.executable`.

## 13.3 Database schema changes must be version-controlled

Never rely on an undocumented manual change made only in a teammate's Workbench or Compass session.

When the schema changes:

1. Update the appropriate SQL or MongoDB initialization/migration script in Git.
2. Test the script against a clean development database or a controlled copy.
3. Update seed data if the change affects expected application behavior.
4. Update the ERD, physical data model, and documentation where applicable.
5. Tell teammates which migration/setup script they must run.
6. Commit the script and related application changes together where practical.

Do not automatically drop and recreate a database every time the application starts.

## 13.4 Team rule for credentials

Each teammate uses their own local credentials. Share variable names and configuration structure, not passwords. If a teammate changes their local MySQL password, they update their own `.env`; they do not commit it.

---

# 14. Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| `Get-Service MySQL97` cannot find the service | Service has a different name or MySQL was not configured as a service | Inspect `Win32_Service` and the installation directory; do not guess a service name |
| `Get-Service MongoDB` cannot find the service | MongoDB was installed without the service option or has a custom service name | Inspect Windows services and the MongoDB installer configuration |
| MySQL service fails to start | Invalid `my.ini`, occupied port, incorrect data directory permissions, or an incompatible existing data directory | Inspect the MySQL error log and service executable path |
| MongoDB service fails to start | Invalid YAML/configuration path, missing data/log directory, permissions problem, or occupied port | Inspect `mongod.cfg`, the MongoDB log, and the service account's directory permissions |
| `mysql --version` works but Python cannot connect | The client is installed, but the server may be stopped, listening on another port, or rejecting the configured user | Check the service, `Test-NetConnection`, server-side version query, host, port, user, and password |
| MySQL error 2003 / connection refused | MySQL is stopped or not listening on `127.0.0.1:13306` | Start `MySQL97`, inspect its port/bind settings, and test TCP port 13306 |
| `mongosh` cannot connect | MongoDB service is stopped or the server is not listening on `127.0.0.1:37017` | Start `MongoDB`, inspect `mongod.cfg`, and test TCP port 37017 |
| PyMongo server-selection timeout | Wrong URI, stopped MongoDB service, wrong port, or network binding issue | Confirm the URI and `MongoDB` service; test port 37017 |
| MySQL `Access denied` | Wrong `.env` password, mismatched account host, or missing database privileges | Verify the `delivery_app` account and grants; keep the host consistent with `127.0.0.1` |
| Python cannot import `mysql.connector` or `pymongo` | Packages were installed into another interpreter or `.venv` is inactive | Activate `.venv`, check `sys.executable`, and run `python -m pip install -r requirements.txt` |
| VS Code runs a different Python | Wrong interpreter selected in VS Code | Run **Python: Select Interpreter** and select `.venv\Scripts\python.exe` |
| Port 13306 or 37017 is already in use | Another service/process is bound to the project's standard port | Identify the process before stopping or reconfiguring it |
| `.env` values appear to be ignored | `.env` is absent, incorrectly named, malformed, or loaded from an unexpected path | Confirm it is exactly named `.env` in the repository root and that the code loads that path |

## 14.1 Identify what owns a port

For MySQL:

```powershell
Get-NetTCPConnection -LocalPort 13306 -State Listen -ErrorAction SilentlyContinue |
    Select-Object LocalAddress, LocalPort, OwningProcess
```

For MongoDB:

```powershell
Get-NetTCPConnection -LocalPort 37017 -State Listen -ErrorAction SilentlyContinue |
    Select-Object LocalAddress, LocalPort, OwningProcess
```

To inspect a process ID returned by those commands:

```powershell
Get-Process -Id <PROCESS_ID>
```

Replace `<PROCESS_ID>` with the numeric ID. Do not terminate an unknown process merely to free the port.

## 14.2 Inspect service executable paths

```powershell
Get-CimInstance Win32_Service |
    Where-Object { $_.Name -match 'mysql|mongo' } |
    Select-Object Name, State, StartMode, PathName
```

This is useful when two different database server versions have been installed side by side.

## 14.3 MySQL error logs

The MySQL error log is normally located in the configured MySQL data directory. The exact path depends on the installation and `my.ini` configuration. Use the actual path rather than assuming every teammate has the same data-directory location.

Do not delete or replace the MySQL data directory as a generic troubleshooting step.

## 14.4 MongoDB logs

The MongoDB log file is specified by `systemLog.path` in `mongod.cfg`. Read the log around the latest service startup attempt. A successful startup normally records that MongoDB is waiting for connections.

Do not delete the MongoDB data directory to clear an ordinary startup error.

---

# 15. Version upgrade policy

Exact reproducibility depends on controlled upgrades. The newest release should not be installed independently by one teammate just because an installer offers it.

When a newer Python, MySQL, MongoDB, or Python-driver release becomes available:

1. One teammate proposes the upgrade and records the current and target versions.
2. Check the official release notes and compatibility documentation.
3. Test the new version on a separate development environment or after making a verified backup.
4. Test the MySQL schema, MongoDB operations, Python drivers, Tkinter startup, and all required CRUD workflows.
5. Update the version table in this manual and the relevant dependency pins.
6. Commit the change and have every teammate apply the same tested upgrade procedure.

Do not upgrade MySQL and MongoDB in the middle of another teammate's database/schema migration without coordinating it.

For MySQL data upgrades, consult the official [MySQL upgrade documentation](https://dev.mysql.com/doc/refman/9.7/en/upgrade-paths.html) and create a backup before proceeding. For MongoDB, consult the official [MongoDB upgrade documentation](https://www.mongodb.com/docs/manual/release-notes/).

---

# 16. Completion checklist

A teammate is ready to develop only after all applicable checks below pass.

## Windows and tools

- [ ] Windows 11, 64-bit.
- [ ] Git for Windows is installed and `git --version` works.
- [ ] Visual Studio Code is installed.
- [ ] VS Code Python extension and Pylance are installed.

## MySQL

- [ ] MySQL Community Server is version 9.7.4 LTS.
- [ ] MySQL service exists as `MySQL97`.
- [ ] Service startup type is Automatic.
- [ ] Service status is Running when needed.
- [ ] MySQL listens on `127.0.0.1:13306`.
- [ ] The MySQL server version has been verified by querying the running server.
- [ ] Root credentials are stored privately.
- [ ] The restricted local application account exists after the schema name is agreed.

## MongoDB

- [ ] MongoDB Community Server is version 9.0.8.
- [ ] MongoDB service exists as `MongoDB`.
- [ ] Service startup type is Automatic.
- [ ] Service status is Running when needed.
- [ ] MongoDB listens on `127.0.0.1:37017`.
- [ ] The running server version has been verified.
- [ ] The data and log directories exist and are writable by the service account.
- [ ] `mongosh` is installed if terminal-based diagnostics are desired.

## Python and repository

- [ ] An installed 64-bit CPython version from 3.12.x through 3.14.x is selected.
- [ ] `python -m tkinter` opens the Tk test window.
- [ ] The GitHub repository is cloned locally.
- [ ] `.venv` was created from the selected supported Python interpreter.
- [ ] VS Code points to `.venv\Scripts\python.exe`.
- [ ] `requirements.txt` contains the agreed pinned packages.
- [ ] Packages install without errors.
- [ ] `python -m pip check` reports no dependency conflicts.
- [ ] `.env` exists locally and is excluded from Git.
- [ ] `scripts/check_connections.py` successfully connects to both database servers.

---

# 17. Official references

Use official vendor documentation as the authority when a download page or installer changes. The version numbers in this manual are a snapshot checked on 20 November 2026.

## MySQL / Oracle

- [MySQL Community Server 9.7 downloads](https://dev.mysql.com/downloads/mysql/9.7.html)
- [MySQL 9.7 Windows installation](https://dev.mysql.com/doc/refman/9.7/en/windows-installation.html)
- [MySQL Configurator](https://dev.mysql.com/doc/refman/9.7/en/mysql-configurator.html)
- [MySQL Windows service management](https://dev.mysql.com/doc/refman/9.7/en/windows-start-service.html)
- [MySQL LTS and Innovation release tracks](https://dev.mysql.com/doc/refman/26.10/en/which-version.html)
- [MySQL Connector/Python downloads](https://dev.mysql.com/downloads/connector/python/)
- [MySQL Connector/Python version compatibility](https://dev.mysql.com/doc/connector-python/en/connector-python-versions.html)
- [MySQL Workbench downloads](https://dev.mysql.com/downloads/workbench/)
- [Microsoft Visual C++ Redistributable](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist)

## MongoDB

- [MongoDB Community Server downloads](https://www.mongodb.com/try/download/community)
- [MongoDB Community installation](https://www.mongodb.com/docs/manual/administration/install-community/)
- [Install MongoDB Community on Windows](https://www.mongodb.com/docs/manual/administration/install-community-windows/)
- [Run MongoDB as a Windows service](https://www.mongodb.com/docs/manual/administration/run-mongodb-windows/)
- [MongoDB 9.0 release notes](https://www.mongodb.com/docs/manual/release-notes/9.0/)
- [PyMongo on PyPI](https://pypi.org/project/pymongo/)
- [PyMongo driver documentation](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/)
- [MongoDB Shell downloads](https://www.mongodb.com/try/download/shell)
- [MongoDB Compass downloads](https://www.mongodb.com/try/download/compass)

## Python / VS Code / Git

- [Python downloads for Windows](https://www.python.org/downloads/windows/)
- [Python release status and support schedule](https://www.python.org/downloads/)
- [Python `venv` documentation](https://docs.python.org/3/library/venv.html)
- [Python Tkinter documentation](https://docs.python.org/3/library/tkinter.html)
- [VS Code Python environments](https://code.visualstudio.com/docs/python/environments)
- [VS Code Python tutorial](https://code.visualstudio.com/docs/python/python-tutorial)
- [Git for Windows downloads](https://git-scm.com/downloads/win)
- [MySQL Connector/Python on PyPI](https://pypi.org/project/mysql-connector-python/)
- [python-dotenv on PyPI](https://pypi.org/project/python-dotenv/)

---

**End of setup manual.**
