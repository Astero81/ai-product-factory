# Release policy

RELEASED:
- Release Gate passed;
- deployment authoritatively confirmed;
- post-deploy verification observed.

RELEASE_READY:
- all pre-production gates passed;
- external deploy/approval remains.

BLOCKED:
- critical dependency/policy/environment prevents safe release.

STOPPED:
- evidence says not to ship.

Rollback for risky changes should define:
- trigger;
- mechanism;
- data compatibility;
- forward-fix alternative.
