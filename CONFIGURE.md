## Configuration

### In Secure Access (idruide console): create the connections

1. Open `Secure Access` > `Connections` and add a `SOAR playbooks (Action API)` connection. Pick the actions playbooks may run: `remove_app`, `reset_passcode`, `shutdown`, `remove_user` and `wipe` are off until you allow them. Set a long random token as its secret.
2. Optional, to quarantine devices or users on every OS: add a `Your security tools (Tag API)` connection with a namespace (e.g. `sekoia`) and a "Non-compliant when" rule (e.g. key `risk`, values `critical`). Set another long random token as its secret.
3. Optional, to have your devices and their serial numbers as Sekoia.io assets: add a `SIEM feed (OCSF)` connection with only the `device.inventory` events. Set another long random token as its secret.

### In Sekoia.io: connect the account

4. Open `Integrations`, search for `idruide Secure Access`, then `Connect an account`:
    - `Base URL`: the URL of your Secure Access hub API.
    - `API key`: the token of the Action API connection.
    - `Tags API key`: the token of the Tag API connection (optional).
    - `SIEM API key`: the token of the SIEM feed connection (optional).
5. For the assets (needs Reveal): open `Configure` > `Assets`, then `New connector` > `idruide devices`, with this account.

### In a playbook

Each device action takes a subject: `serialNumber`, `imei`, `meid`, `username` or `email`. It reaches every enrolled device of that subject and sends each the command of its OS. The result lists the devices that got it (`sent`) and those whose OS cannot do it (`unsupported`). What the device did comes back to Sekoia.io as `device.remediation` events through the "idruide Secure Access" intake.

`Set tags` with `{"risk": "critical"}` makes the subject non-compliant through the Tag API connection's rule; `Clear tags` releases it.
