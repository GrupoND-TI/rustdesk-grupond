# macOS (Admin/Atendimento GrupoND) — assinatura + notarização

Como deixar os `.dmg` do macOS **assinados com Developer ID e notarizados**, pra
abrirem **sem o aviso do Gatekeeper** (hoje, sem assinatura, o usuário precisa dar
botão direito no `.app` → "Abrir" na 1ª vez).

Diferente do iOS, aqui **não** é App Store nem TestFlight: é distribuição direta do
`.dmg` (Developer ID), que é o jeito normal de entregar um app Mac fora da loja.

## Como o workflow se comporta

Workflow: `.github/workflows/build-mac-grupond.yml` (Actions → **Build GrupoND macOS Versions**).

- **COM** os secrets abaixo → o `.app` é assinado com **Developer ID + hardened
  runtime**, o `.dmg` é assinado, **notarizado** na Apple e **stapled** (abre liso).
- **SEM** os secrets → fallback automático para **assinatura ad-hoc** (como hoje): o
  `.dmg` abre, mas na 1ª vez exige botão direito no `.app` → "Abrir".

Não precisa mexer no YAML: o próprio workflow detecta se os secrets existem.

## O que o Erik precisa providenciar (lado Apple)

1. **Certificado "Developer ID Application"** da conta Apple Developer do Grupo ND,
   exportado como **.p12** (com a chave privada) + a **senha** do .p12.
   - No Xcode: *Settings → Accounts → (time) → Manage Certificates → + → Developer ID
     Application*. Depois, no **Keychain Access**, botão direito no certificado →
     *Export* → formato `.p12` → define uma senha.
   - (Alternativa sem Xcode: criar no portal `developer.apple.com` a partir de um CSR
     gerado no Keychain Access, instalar e exportar o .p12 do mesmo jeito.)
2. **App Store Connect API Key** para a **notarização** — é a **mesma chave** usada no
   iOS (ver `docs/ios-handoff-erik.md`): arquivo **.p8** + **Key ID** + **Issuer ID**
   (App Store Connect → *Users and Access → Integrations/Keys*). Se o iOS já tiver
   cadastrado `APPSTORE_API_*`, **o macOS reaproveita os mesmos** — não precisa criar de novo.

> A notarização funciona com qualquer App Store Connect API Key da conta; não exige
> certificado separado além do Developer ID Application.

## Secrets para cadastrar no repositório

GitHub → Settings → Secrets and variables → Actions → New repository secret:

| Secret | Conteúdo |
|---|---|
| `MAC_DEV_ID_CERT_P12_BASE64` | o `.p12` do Developer ID em base64 (`base64 -i cert.p12`) |
| `MAC_DEV_ID_CERT_PASSWORD` | senha do `.p12` |
| `APPSTORE_API_KEY_ID` | Key ID da API do App Store Connect *(mesmo do iOS)* |
| `APPSTORE_API_ISSUER_ID` | Issuer ID da API *(mesmo do iOS)* |
| `APPSTORE_API_PRIVATE_KEY_BASE64` | o `.p8` em base64 *(mesmo do iOS)* |

> Gerar base64 no macOS: `base64 -i arquivo -o saida.txt` e colar o conteúdo.
> Só o par `MAC_DEV_ID_CERT_*` é exclusivo do macOS; os `APPSTORE_API_*` são
> compartilhados com o build iOS.

## Depois de cadastrar

É só **re-rodar** o workflow **Build GrupoND macOS Versions** (Run workflow). Os `.dmg`
sairão assinados + notarizados automaticamente. Pra conferir num Mac:

```
spctl -a -vvv -t install SeuApp.dmg      # deve dizer "accepted / Notarized Developer ID"
codesign --verify --deep --strict -vvv SeuApp.app
```

## Observações

- **Capacidade de runner ARM:** builds Apple Silicon (`macos-15`) às vezes ficam muito
  tempo na fila por falta de runner do GitHub — não é erro de assinatura; se um job
  falhar com "not acquired by Runner", é só re-rodar o job.
- **1ª rodada com assinatura:** a notarização pode reclamar de algum binário aninhado
  que não ficou com hardened runtime. Se acontecer, o log do `notarytool` aponta o
  arquivo — me manda que eu ajusto a etapa de `codesign` no workflow.
- O `.dmg` Intel (`x86_64`) roda normalmente em Macs Apple Silicon via **Rosetta 2**,
  então mesmo sem o build ARM nativo dá pra cobrir todos os Macs.
