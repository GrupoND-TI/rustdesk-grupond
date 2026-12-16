# Admin GrupoND (iOS) — handoff para publicação

Pacote para o **Erik** subir o app iOS na conta Apple Developer do Grupo ND.

## O que é

- App **"Admin GrupoND"** para iPhone/iPad — a variante **controladora** do nosso
  RustDesk (quem acessa as máquinas). No iOS só faz sentido o papel de controlador:
  a Apple não permite controlar um iPhone remotamente, então **não há** variante
  "Atendimento" (cliente/controlado) no iOS.
- Servidor já embutido no build: `rustdesk.grupond.tv.br` (mesma chave pública dos
  outros apps). Nada a configurar no app depois de instalado.

## Como o build acontece

O build é feito no **GitHub Actions** (não precisa montar o toolchain de Rust/vcpkg
num Mac). Workflow: **`.github/workflows/build-ios-grupond.yml`** → aba Actions →
**Build GrupoND iOS (IPA)** → Run workflow.

- **Sem** os secrets de assinatura → gera um IPA **sem assinatura** (só valida o build).
- **Com** os secrets → gera o IPA **assinado** e, se você marcar `upload_testflight`,
  envia direto para o **TestFlight**.

## O que o Erik precisa providenciar (lado Apple)

1. **Team ID** da conta Apple Developer (10 caracteres, ex.: `AB12CD34EF`).
2. **App ID / Bundle Identifier** registrado no portal, igual ao que está no workflow:
   `br.com.grupond.admin`. Se preferir outro, me avise que eu troco no projeto
   (`Info.plist`/workflow) — tem que bater exatamente com o provisioning profile.
3. **App record no App Store Connect** com esse bundle id (nome "Admin GrupoND").
4. **Certificado de Distribuição** (Apple Distribution) exportado como **.p12**
   (com a chave privada) + a senha do .p12.
5. **Provisioning profile** do tipo **App Store** para esse App ID (arquivo
   `.mobileprovision`) — anote o **nome** do profile.
6. **App Store Connect API Key** (para o upload automático): arquivo **.p8** +
   **Key ID** + **Issuer ID** (em App Store Connect → Users and Access → Integrations/Keys).

## Secrets para cadastrar no repositório

GitHub → Settings → Secrets and variables → Actions → New repository secret. O
workflow lê exatamente estes nomes:

| Secret | Conteúdo |
|---|---|
| `IOS_TEAM_ID` | Team ID (texto) |
| `IOS_DIST_CERT_P12_BASE64` | o `.p12` em base64 (`base64 -i cert.p12`) |
| `IOS_DIST_CERT_PASSWORD` | senha do `.p12` |
| `IOS_PROVISIONING_PROFILE_BASE64` | o `.mobileprovision` em base64 |
| `IOS_PROVISIONING_PROFILE_NAME` | nome do profile (texto, como no portal) |
| `APPSTORE_API_KEY_ID` | Key ID da API do App Store Connect |
| `APPSTORE_API_ISSUER_ID` | Issuer ID da API |
| `APPSTORE_API_PRIVATE_KEY_BASE64` | o `.p8` em base64 |

> Para gerar base64 no macOS: `base64 -i arquivo -o saida.txt` e cole o conteúdo.

## Passo a passo para subir (TestFlight)

1. Cadastrar os secrets acima.
2. Criar o app no App Store Connect com o bundle id `br.com.grupond.admin`.
3. Actions → **Build GrupoND iOS (IPA)** → Run workflow → marcar **`upload_testflight`**.
4. Ao terminar, o build aparece em **App Store Connect → TestFlight** (alguns minutos
   de processamento). Adicionar os testers internos (o time de TI) e distribuir.

Para **App Store público** depois, é o mesmo build — muda só a etapa de "enviar para
revisão" dentro do App Store Connect.

## Pendências conhecidas (me devolve que eu ajusto no projeto)

- **Ícone:** o app ainda está com o ícone padrão do RustDesk no iOS. Se o marketing
  passar o PNG 1024×1024 (sem transparência) do símbolo ND, eu gero o `AppIcon` e
  commito — a Apple **exige** ícone próprio na revisão.
- **Bundle id:** confirmar `br.com.grupond.admin` ou me dizer o definitivo.
- **Primeira execução do workflow:** CI de iOS costuma pedir um ajuste fino na
  primeira rodada (nome do profile, versão do Rust). Se travar, me manda o log do
  passo que falhou que eu corrijo rápido.

## Observação técnica

- Variante única: **admin/controlador** (`APP_NAME=Admin GrupoND`, `RS_HIDE_NETWORK=1`).
- Build nativo arm64 (iPhone/iPad reais; não roda em simulador x86).
- Versão do app: vem do `pubspec.yaml` do Flutter (`CFBundleShortVersionString` /
  `CFBundleVersion`). Se precisar subir número de build para o TestFlight aceitar um
  reenvio, é lá que muda.
