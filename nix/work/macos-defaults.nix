{ config, ... }:
{
  system.defaults = {
    NSGlobalDomain = {
      AppleShowAllExtensions = true;
      ApplePressAndHoldEnabled = false;
      InitialKeyRepeat = 15;
      KeyRepeat = 2;
      NSAutomaticCapitalizationEnabled = false;
      NSAutomaticDashSubstitutionEnabled = false;
      NSAutomaticPeriodSubstitutionEnabled = false;
      NSAutomaticQuoteSubstitutionEnabled = false;
      NSAutomaticSpellingCorrectionEnabled = false;
      NSDocumentSaveNewDocumentsToCloud = false;
      "com.apple.keyboard.fnState" = true; # F1-F12 without Fn
    };

    dock = {
      autohide = true;
      autohide-delay = 0.0;
      autohide-time-modifier = 0.2;
      show-recents = false;
      expose-group-apps = true; # AeroSpace: readable Mission Control
      mru-spaces = false; # AeroSpace: keep Spaces in a fixed order
    };

    # AeroSpace: one Space across all displays avoids window glitches
    spaces.spans-displays = true;

    # AeroSpace does the tiling; stop macOS from fighting it
    WindowManager = {
      EnableStandardClickToShowDesktop = false; # clicking a gap would hide all windows
      EnableTilingByEdgeDrag = false;
      EnableTopTilingByEdgeDrag = false;
      EnableTiledWindowMargins = false;
    };

    finder = {
      AppleShowAllFiles = true;
      FXRemoveOldTrashItems = true; # empty Trash items after 30 days
    };

    screencapture = {
      location = "~/Pictures/Screenshots";
      disable-shadow = true;
    };
  };

  # Idle minutes until the Mac sleeps.
  power.sleep.computer = 30;

  # Free Ctrl+arrows for Rex/nvim pane navigation: disable Mission Control (32),
  # App Exposé (33) and Space switching (79, 81).
  # Free Ctrl+Space: disable "Select the previous input source" (60).
  # Spec: id, char, key code, modifiers. -dict-add keeps other hotkeys.
  system.activationScripts.postActivation.text = ''
    sudo -u ${config.system.primaryUser} bash -c '
      for spec in "32 65535 126 8650752" "33 65535 125 8650752" "79 65535 123 8650752" "81 65535 124 8650752" "60 32 49 262144"; do
        set -- $spec
        defaults write com.apple.symbolichotkeys AppleSymbolicHotKeys -dict-add $1 \
          "<dict><key>enabled</key><false/><key>value</key><dict><key>parameters</key><array><integer>$2</integer><integer>$3</integer><integer>$4</integer></array><key>type</key><string>standard</string></dict></dict>"
      done
      /System/Library/PrivateFrameworks/SystemAdministration.framework/Resources/activateSettings -u
    '
  '';
}
