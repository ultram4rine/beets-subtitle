# beets-subtitle-plugin

Extract and apply subtitle to songs while importing.

Add to plugins:

```yaml
plugins: subtitle
```

Set keywords:

```yaml
subtitle:
  keywords:
    - mix
    - remix
    - cut
    - remastered
    - instrumental
    - radio
```

Update paths:

```yaml
paths:
    default: $albumartist/$album%aunique{}/$track $title%ifdef{subtitle, ($subtitle)}
    singleton: Non-Album/$artist/$title%ifdef{subtitle, ($subtitle)}
    comp: Compilations/$album%aunique{}/$track $title%ifdef{subtitle, ($subtitle)}
```
