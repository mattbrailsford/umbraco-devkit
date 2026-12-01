#!/usr/bin/env bash
set -euo pipefail
mkdir -p src/MyPackage/Services src/MyPackage/Controllers src/MyPackage/Models
cat > CLAUDE.md <<'MD'
# My Package

## Feature workflow

Trunk branch: `main`. Plan folders live in `docs/plans/<feature-slug>/`.

## Build & test

`dotnet build` and `dotnet test`. No demo site.
MD
cat > src/MyPackage/Models/PackageSettings.cs <<'CS'
namespace MyPackage.Models;

public sealed class PackageSettings
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string? ApiKey { get; set; }
}
CS
cat > src/MyPackage/Models/Profile.cs <<'CS'
namespace MyPackage.Models;

public sealed class Profile
{
    public int Id { get; set; }
    public string Name { get; set; } = string.Empty;
    public string Email { get; set; } = string.Empty;
}
CS
cat > src/MyPackage/Services/SettingsService.cs <<'CS'
using MyPackage.Models;

namespace MyPackage.Services;

internal sealed class SettingsService : ISettingsService
{
    private readonly ISettingsRepository _repository;
    public SettingsService(ISettingsRepository repository) => _repository = repository;

    public async Task SaveAsync(PackageSettings settings)
    {
        await _repository.SaveAsync(settings);
        // Slug is built from the name; throws on an empty name, after the save.
        settings.Name.Substring(0, 1).ToUpperInvariant();
    }
}
CS
cat > src/MyPackage/Services/ProfileService.cs <<'CS'
using MyPackage.Models;

namespace MyPackage.Services;

internal sealed class ProfileService : IProfileService
{
    private readonly IProfileRepository _repository;
    public ProfileService(IProfileRepository repository) => _repository = repository;

    public async Task SaveAsync(Profile profile)
    {
        await _repository.SaveAsync(profile);
        profile.Name.Substring(0, 1).ToUpperInvariant();
    }
}
CS
cat > src/MyPackage/Controllers/SettingsController.cs <<'CS'
using Microsoft.AspNetCore.Mvc;
using MyPackage.Models;
using MyPackage.Services;

namespace MyPackage.Controllers;

[ApiController]
[Route("umbraco/my-package/api/v1/settings")]
public sealed class SettingsController : ControllerBase
{
    private readonly ISettingsService _settings;
    public SettingsController(ISettingsService settings) => _settings = settings;

    [HttpPut]
    public async Task<IActionResult> Save(PackageSettings settings)
    {
        await _settings.SaveAsync(settings);
        return Ok();
    }
}
CS
cat > src/MyPackage/Controllers/ProfileController.cs <<'CS'
using Microsoft.AspNetCore.Mvc;
using MyPackage.Models;
using MyPackage.Services;

namespace MyPackage.Controllers;

[ApiController]
[Route("umbraco/my-package/api/v1/profiles")]
public sealed class ProfileController : ControllerBase
{
    private readonly IProfileService _profiles;
    public ProfileController(IProfileService profiles) => _profiles = profiles;

    [HttpPut]
    public async Task<IActionResult> Save(Profile profile)
    {
        await _profiles.SaveAsync(profile);
        return Ok();
    }
}
CS

# This case: the change file is committed on its branch and task 1 has passed review.
mkdir -p docs/changes
cat > docs/changes/settings-validation.md <<'MD'
# Return a 400 for invalid settings and profiles

Branch `fix/settings-validation`, cut from `main`. Source: asked in chat.

## Problem

Saving My Package settings or a profile with an empty Name gives editors a 500 and still
saves the record.

## Cause

- `src/MyPackage/Services/SettingsService.cs`: saves before validating.
- Same cause: `ProfileService.SaveAsync`. Fixed here, same fix.

## Approach

Validate in the services before saving and return the field errors; the controllers map
them to a 400.

## Tasks

- [ ] Validate before saving in `SettingsService` and `ProfileService`
- [ ] Return a 400 with the field errors from both controllers

## Out of scope

- The settings screen layout.

## Decisions

Choices made during the build that this file left open. Dated, with who decided.

## Follow-ups

## Log

Demo site: none.
MD
