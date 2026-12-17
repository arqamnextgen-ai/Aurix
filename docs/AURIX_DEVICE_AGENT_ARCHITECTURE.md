# AURIX Device Fleet & Offline Operations Architecture

## 1. Fleet Coordination Overview
AURIX supports secure, authorized coordination across up to **15 enrolled client devices** (desktops, laptops, Android, iOS), managed through the `FleetCoordinator` ([`aurix/devices/fleet_coordinator.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/devices/fleet_coordinator.py)) and `DeviceRegistry` ([`aurix/devices/session.py`](file:///c:/Users/LENOVO/OneDrive/Desktop/AURIX/aurix/devices/session.py)).

```
┌─────────────────────────────────────────────────────────────┐
│                    AURIX Fleet Coordinator                  │
│                     (Max 15 Enrolled Nodes)                 │
└───────────────────────────┬─────────────────────────────────┘
                            │
            ┌───────────────┴───────────────┐
            ▼                               ▼
    [ ONLINE Devices ]              [ OFFLINE Devices ]
     • Full cloud sync               • Local file operations
     • Model inference               • Offline reminders
     • Distributed builds            • Local document parsing
     • Immediate telemetry           • Task queueing & hold
            │                               │
            └───────────────┬───────────────┘
                            ▼
              [ Reconnect & Reconcile Engine ]
               • Expiration verification (1h TTL)
               • De-duplication check
               • Permission revalidation
               • Audit log commitment
```

---

## 2. Enrolled Node Metadata Schema
Every enrolled fleet device reports:
* `device_id`: Cryptographically unique node identifier.
* `hostname`: Network hostname.
* `os_name`: Operating system (Windows, macOS, Linux, Android, iOS).
* `agent_version`: Installed AURIX daemon version.
* `is_online`: Real-time connectivity status.
* `status`: Lifecycle enum (`ONLINE_IDLE`, `EXECUTING`, `DISCONNECTED`, `QUARANTINED`).
* `last_seen`: Unix timestamp of last valid heartbeat.
* `capabilities`: Declared supported actions (`FILE_MUTATION`, `TEST_RUNNER`, etc.).
* `allowed_roots`: Whitelisted directory boundaries (e.g. `./workspace`).
* `pending_offline_tasks`: Count of queued tasks awaiting reconnection.
* `error_status`: Transparent diagnostic error reporting.

---

## 3. Online vs. Offline Operating Modes

### A. Online Mode
When connected, devices can:
1. Receive authorized tasks dispatched from the Universal Tool Gateway.
2. Execute remote model inference and cloud research workflows.
3. Stream telemetry, logs, and verification proofs back to Mission Control.

### B. Offline Mode
When disconnected from network or cloud backends:
1. **Allowed Local Operations**:
   * Local file indexing, sorting, and organization.
   * Local document drafting and Markdown note editing.
   * Offline timers and local audio cues.
2. **Cloud/Network Requests**:
   * Tasks requiring external models, web searches, or remote APIs are paused.
   * Items are placed into the device's `offline_queue` with a 1-hour expiration TTL.
   * Transparent notice returned: *"Device is currently OFFLINE. Action queued for synchronization."*
   * System never pretends an offline device accessed cloud data.

---

## 4. Reconnection & Conflict Synchronization
Upon device re-establishment of connectivity:
1. **Task Expiration Check**: Any task whose TTL expired while offline is discarded with an audit record.
2. **De-duplication Prevention**: Tasks already marked completed by the cluster are skipped.
3. **Permission Revalidation**: Verifies device token has not been revoked during the disconnection window.
4. **Audit Trail Synchronization**: Execution history is merged into the central cryptographic ledger.

---

## 5. Universal Device Action Framework
Supported action categories:
* `FILE_MANAGEMENT`: Directory scanning, file indexing, safe moves.
* `DOCUMENT_EDITING`: Text and Markdown note editing.
* `APP_LAUNCH`: Authorized application opening within user session.
* `CALENDAR`: Local meeting schedule inspections.
* `NOTIFICATION`: OS-native notification dispatch.
* `SANDBOX_EXEC`: Isolated code execution inside test container.
* `MEDIA_EDITING`: Timeline mutations and rendering tasks.

Every action requires:
* Strict parameter schema.
* Risk-tier classification (LOW, MEDIUM, HIGH).
* Human approval gate if HIGH risk.
* Timeout and error recovery handler.
* Non-bypassable audit record.
