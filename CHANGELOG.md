# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- Encrypted fields no longer re-derive the encryption key (PBKDF2, 100,000 iterations) on every read and write; the key is now derived once per process and `SECRET_KEY` (#40)

## [0.6.0] - 2026-12-06

### Changed
- Bumped the `netbox-zabbix-sync` dependency from 4.0.1 to 4.2.0, which adds support for Zabbix 8.0

### Removed
- The `extended_site_properties` sync option, which was removed from the netbox-zabbix-sync library in 4.2.0, is no longer shown in the sync config form or the setup wizard

## [0.5.2] - 2026-09-30

### Fixed
- The package version is now derived from the git tag via `setuptools_scm`, instead of a hardcoded string in `pyproject.toml` and `netbox_zabbix_sync_plugin/__init__.py`. Those two files had drifted from the actual release tag (`v0.5.1` was tagged without updating them), which made the automated PyPI publish step build version `0.5.0` again — a version that already existed on PyPI — and fail silently. `v0.5.1` was never published to PyPI as a result; this release (`0.5.2`) is the first one after the fix and supersedes it.
- The PyPI publish workflow now triggers on publishing a GitHub Release rather than on every tag push, and verifies the built package version matches the release tag before uploading.

### Security
- All plugin pages now enforce NetBox permissions. Previously any logged-in user could view and change connect config (NetBox/Zabbix credentials) and sync config, run the setup wizard, trigger syncs and read sync logs and Zabbix data. Viewing requires `view_synchronizationrunner`, changing or starting a sync requires `change_synchronizationrunner`, and NetBox permission constraints are honoured (a runner excluded by a constraint returns 404).
- The setup wizard can no longer be used to gain privileges:
  - Local mode creates a service account with its own permissions and API token, so it now requires permission to add and change users, object permissions and tokens.
  - Updating an existing runner through the wizard requires change permission on that runner.
  - The bootstrap step requires `extras.add_customfield`, `extras.add_configcontext` or `extras.add_customlink` for the objects it is asked to create.
- The Zabbix tab now applies the user's device and virtual machine permission constraints, and only shows runners the user may view.
- The Zabbix tab's data endpoint takes a device or VM instead of a raw Zabbix host ID, so Zabbix data can only be fetched for objects the user can see.
- Force sync and the sync form only offer runners the user may change and devices and VMs the user may view.

### Known issues
- NetBox 4.7.0 and later: new devices are not synced to Zabbix until the library supports NetBox 4.7 (see `COMPATIBILITY.md`).

## [0.5.0] - 2026-09-22

### Release Summary
Minor release restoring compatibility with current NetBox releases. No plugin code changes were required — the codebase did not use any of the APIs removed or changed in NetBox 4.6/4.7 (hierarchical/ltree models, `Service.protocol`/`ports`, the `querystring` template tag, `registry['models']`, `DEFAULT_ACTION_PERMISSIONS`, etc.). This release simply raises the declared compatibility ceiling and verifies it in CI.

### Changed
- Raised `max_version` from `4.5.99` to `4.7.99` in the plugin config to allow installation on NetBox 4.6 and 4.7
- CI now runs integration tests against both NetBox v4.5.5 (minimum supported) and v4.7.1 (latest) to guard the full supported range
- Bumped the `netbox-types` dev dependency to `>=4.6.5` for accurate type stubs
- Added a `Framework :: Django :: 6.0` classifier alongside the existing `5.1` one, since NetBox 4.6 upgraded its underlying Django version

## [0.1.0] - 2026-03-06

### Release Summary
Initial release of NetBox Zabbix Sync Plugin. This is a **minor** release introducing basic functionality for managing netbox_zabbix_sync resources in NetBox.

### Added
- Initial plugin structure with Netbox_Zabbix_Sync model
- Basic CRUD operations through NetBox UI
- Change logging and journaling support
- Custom fields and tags support
- REST API endpoints for programmatic access
- GraphQL support for flexible queries
- Comprehensive test suite
- Documentation with MkDocs

### Fixed
- N/A (initial release)

### Changed
- N/A (initial release)

### Deprecated
- N/A (initial release)

### Removed
- N/A (initial release)

### Security
- N/A (initial release)

---

## Release Notes Template for Future Versions

When creating a new release, use this template:

```markdown
## [X.Y.Z] - YYYY-MM-DD

### Release Summary
Brief narrative summary describing the release type (major/minor/patch) and key highlights.

### **Breaking Changes**
<!-- Only include this section if there are breaking changes -->
- **[#issue]** Description of breaking change and migration path
- Link to detailed migration guide if needed

### Added
- New features and capabilities

### Fixed
- Bug fixes with issue references

### Changed
- Changes to existing functionality

### Deprecated
- Features marked for future removal

### Removed
- Features that have been removed

### Security
- Security improvements and fixes
```

---

**Best Practice**: For clear release communication, ensure each release includes:
1. Narrative summary characterizing the release type (major/minor/patch)
2. Clear indicators for bugs, features, or enhancements
3. Bold "Breaking Changes" header when applicable with migration guidance
4. Detailed changelog with issue references
