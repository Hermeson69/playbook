---
paths:
  - "**/*.dart"
  - "**/pubspec.yaml"
  - "**/l10n.yaml"
  - "**/*.arb"
---
# Flutter
Só vale se o projeto tiver `pubspec.yaml` com `flutter`. O que o projeto já usa vence estas regras.

- Para idiomas e locales, use `AppLocalizations.supportedLocales` como fonte única (ou um único `pt` consistente em todo o app), nunca listas divergentes de locales espalhadas pelo código.
- Mantenha validação visual em widget/emulador ou browser real (quando web) após mudanças de layout, tema ou responsividade; análise estática não valida pixel.
