# idruide Secure Access: detection rules for Sekoia.io

43 single-event rules and 6 correlation rules. The single-event rules are in the [intake format](https://github.com/SEKOIA-IO/intake-formats/pull/3034), under review by Sekoia.io; the correlation rules are in [correlation](correlation).

**Recommended** rules are meant to be enabled from the start, **optional** ones (effort `master`) depending on the organization. Severity is from 0 to 100.

## Device security

| Rule                              | Detects                                                                                                            | Severity | Use         | False positives                                                                                |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------ | -------- | ----------- | ---------------------------------------------------------------------------------------------- |
| Compromised Device                | The device is rooted, or its hardware attestation no longer proves that it is genuine. Android only.               | 80       | recommended | Development devices with an unlocked bootloader.                                               |
| Play Integrity Failed             | Google Play Integrity refuses the device: modified system, unlocked bootloader or uncertified build. Android only. | 70       | recommended | Uncertified devices, test devices.                                                             |
| Known Exploited Vulnerability     | The device runs an OS version with a vulnerability known to be exploited.                                          | 70       | recommended | Many devices at once when a vulnerability is added to the list.                                |
| EDR Missing                       | No known EDR runs on the device.                                                                                   | 60       | recommended | Devices enrolled before the EDR is deployed.                                                   |
| Secure Boot Disabled              | Secure Boot is off: the boot chain of the device is not verified. Linux only.                                      | 60       | recommended | Virtual machines, firmware without Secure Boot.                                                |
| SELinux Or AppArmor Not Enforcing | Mandatory access control (SELinux, AppArmor) is not enforced on the device. Linux only.                            | 60       | recommended | Distributions without SELinux or AppArmor.                                                     |
| Unexpected Local Administrator    | A local account has administrator rights it should not have. Linux only.                                           | 60       | recommended | Accounts of support teams missing from the allowed list.                                       |
| Critical OS Vulnerability         | A newer OS version fixes a critical vulnerability the device still has.                                            | 60       | optional    | Many devices at once when an update is published.                                              |
| Disk Not Encrypted                | The disk of the device is not encrypted: its data can be read if it is stolen. Linux only.                         | 50       | recommended | Devices installed without encryption: expected on every enrollment until they are reinstalled. |
| Firewall Disabled                 | The firewall of the device is not active. Linux only.                                                              | 50       | recommended | Policy not applied yet on a new device.                                                        |
| Passcode Missing Or Too Weak      | The passcode of the device is missing or does not meet the policy.                                                 | 50       | recommended | New devices before the user sets a passcode.                                                   |
| Unsupported Operating System      | The device runs an OS version that no longer gets security updates.                                                | 50       | optional    | Many devices at once when a version reaches its end of support.                                |
| Security Policy Not Applied       | The configuration sent to the device is not applied, or was changed on the device.                                 | 40       | optional    | New devices during their first minutes.                                                        |
| SSH Password Login Enabled        | The SSH server of the device accepts passwords. Linux only.                                                        | 40       | optional    | Development machines.                                                                          |
| Security Check Waived On A Device | An exception hides a failing check on encryption, EDR or the integrity of a device.                                | 40       | optional    | Exceptions approved by the security team.                                                      |
| Device Silent                     | The device has not reported for longer than allowed: lost, stolen, or its management removed.                      | 30       | optional    | Holidays, devices in stock.                                                                    |
| Late OS Updates                   | The device is behind on OS updates or security patches.                                                            | 30       | optional    | Frequent: better suited to reports than to alerts.                                             |
| Factory Reset Protection Off      | Factory reset protection is off: a stolen device can be reset and reused. Android only.                            | 30       | optional    | Devices whose policy does not set it yet.                                                      |
| Required Application Missing      | An application the organization requires is not installed on the device.                                           | 30       | optional    | New devices while their applications install.                                                  |
| Device Became Non-Compliant       | The device went from compliant, or unknown, to non-compliant.                                                      | 30       | optional    | Overlaps with the rules on each check: for tracking, not for automatic response.               |

## Signals from other tools

| Rule                                          | Detects                                                                                                  | Severity | Use         | False positives                                                 |
| --------------------------------------------- | -------------------------------------------------------------------------------------------------------- | -------- | ----------- | --------------------------------------------------------------- |
| User Account Flagged By The Identity Provider | The identity provider reports the account of the user of the device as disabled, compromised or at risk. | 70       | recommended | Accounts disabled when people leave.                            |
| High Risk Reported By A Security Tool         | A security tool connected to Secure Access reports a high risk for the device or its user.               | 70       | recommended | Depends on the reporting tool.                                  |
| Device Flagged By A Security Tool             | A tool tagged the device or its user with a value that Secure Access treats as non-compliant.            | 70       | recommended | Depends on the tagging tool; a playbook can set the tag itself. |

## Administrator activity

| Rule                             | Detects                                                                                        | Severity | Use         | False positives                                 |
| -------------------------------- | ---------------------------------------------------------------------------------------------- | -------- | ----------- | ----------------------------------------------- |
| Identity Provider Changed        | The identity provider users sign in with was added, changed or removed.                        | 70       | recommended | Certificate or secret renewal.                  |
| Device Wipe Requested            | An administrator asked for the erasure of one or more devices.                                 | 60       | recommended | Devices being replaced or returned.             |
| Device Management Removed        | An administrator removed the management of a device with a command. Linux only.                | 50       | recommended | Devices leaving the fleet.                      |
| Device Unlock Secret Retrieved   | An administrator retrieved an unlock PIN, a rescue password or an Activation Lock bypass code. | 50       | recommended | Support helping a user who is locked out.       |
| Administrator Created            | A new administrator can manage the fleet.                                                      | 50       | recommended | New members of the IT team.                     |
| Policy Deleted                   | An administrator deleted a configuration policy.                                               | 50       | recommended | Clean-up of old policies.                       |
| Device Passcode Reset            | An administrator reset the passcode of a device.                                               | 40       | optional    | Support helping a user who forgot the passcode. |
| Maintenance Mode Enabled         | An administrator suspended the policies of a device.                                           | 40       | recommended | Planned work by support.                        |
| Administrator Changed Or Removed | The rights or the account of an administrator were changed or removed.                         | 40       | optional    | Changes in the IT team.                         |
| Device Or Enrollment Deleted     | An administrator deleted a device or its enrollment: it is no longer managed.                  | 40       | optional    | Devices leaving the fleet.                      |

## Secure Access changes

| Rule                                      | Detects                                                                                                          | Severity | Use         | False positives                                                                          |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | -------- | ----------- | ---------------------------------------------------------------------------------------- |
| Secure Access Connection Removed          | A connection to a security tool or an identity provider was removed: it no longer gets the state of the devices. | 60       | recommended | Replacement of a tool. Removing the Sekoia.io connection itself may not reach Sekoia.io. |
| Secure Access Connection Added Or Changed | A connection to a security tool or an identity provider was added or changed.                                    | 40       | optional    | Setting up a tool, renewing a token.                                                     |
| Security Exception Approved               | An exception to a compliance check was approved.                                                                 | 40       | optional    | Expected part of the exception process.                                                  |
| Compliance Requirements Changed           | The frameworks or the checks required by Secure Access were changed.                                             | 40       | recommended | Compliance work by the security team.                                                    |

## Commands on devices

| Rule                | Detects                                                                                                                        | Severity | Use         | False positives                     |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------ | -------- | ----------- | ----------------------------------- |
| Lock Or Wipe Failed | The device did not carry out a lock, a lost mode or a wipe: a lost device may still be open.                                   | 60       | recommended | Devices that are switched off.      |
| Device Wiped        | The device confirmed that it erased itself. Also covers wipes sent by a playbook, which the administrator audit does not show. | 50       | optional    | Devices being replaced or returned. |

## Applications

| Rule                                | Detects                                                                 | Severity | Use         | False positives                                          |
| ----------------------------------- | ----------------------------------------------------------------------- | -------- | ----------- | -------------------------------------------------------- |
| Rooting Or Offensive Tool Installed | An application used to root a device or to attack others was installed. | 70       | recommended | Developers and security teams.                           |
| Security Agent Removed              | A security agent was removed from the device.                           | 70       | recommended | Replacement of the security tool.                        |
| Remote Access Tool Installed        | A remote control application was installed on the device.               | 50       | optional    | The tool the support team uses: remove it from the list. |
| Tor Installed                       | An application that hides traffic through Tor was installed.            | 40       | optional    | Permitted uses, such as journalists.                     |

## Correlation (several events)

To create by hand in Sekoia.io from `correlation/`: none of the formats Sekoia.io publishes ships this kind of rule.

| Rule                                      | Detects                                                                                                           | Severity | Use         | False positives                                                |
| ----------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | -------- | ----------- | -------------------------------------------------------------- |
| Mass Wipe Requested                       | The same administrator sends 5 wipe commands within an hour. One command can target many devices and counts once. | 90       | recommended | Renewal of a fleet.                                            |
| Several Protections Off On A Device       | 3 different protections fail on the same device within an hour.                                                   | 80       | recommended | New devices, which fail several checks when they enroll.       |
| Mass Deletion By An Administrator         | The same administrator deletes 10 objects within an hour.                                                         | 80       | recommended | Clean-up, end of the school year.                              |
| Many Devices Became Non-Compliant         | 10 devices become non-compliant within an hour: an incident, or a policy mistake.                                 | 70       | optional    | A new requirement. Adjust the number to the size of the fleet. |
| Repeated Denied Administrator Actions     | The same administrator is refused 5 actions within an hour.                                                       | 60       | recommended | A role with missing rights.                                    |
| Many Policies Changed By An Administrator | The same administrator changes 10 different policies within an hour.                                              | 50       | optional    | Reorganization of the policies.                                |

## Left out on purpose

Wallpaper, battery, free storage, uptime and hardware-bound encryption checks, daily inventories, application updates, and commands that succeed: useful in reports, noise as alerts.
