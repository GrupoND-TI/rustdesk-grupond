# Handoff Apple — RustDesk GrupoND (iOS + macOS)

Erik, o **build já está pronto e automatizado** no GitHub Actions. O que falta é só o
**lado Apple** (certificados, perfis e chave da conta Apple Developer do Grupo ND).
Este documento é o passo a passo do que **você** precisa fazer. No fim tem a tabela de
tudo que deve ser entregue.

---

## Visão geral (leia isto primeiro)

- São dois alvos: **iOS** (app "Admin GrupoND", só o papel de controlador) e **macOS**
  (apps "Admin GrupoND" e "Atendimento GrupoND").
- **iOS** vai para o **TestFlight** (a Apple exige assinatura — não dá pra instalar IPA
  sem assinar).
- **macOS** é um `.dmg` **Developer ID + notarizado** (abre sem aviso do Gatekeeper).
- Tudo é compilado no **GitHub Actions** — você **não** precisa montar ambiente de build
  nem rodar nada além de gerar/exportar as credenciais Apple.
- O servidor já está embutido nos apps (`rustdesk.grupond.tv.br`); nada a configurar
  depois de instalado.

## Pré-requisitos

- Acesso à **conta Apple Developer do Grupo ND** com permissão de **Admin** ou
  **App Manager**.
- Um **Mac com Xcode** (necessário para gerar e exportar os certificados `.p12`).

---

## Parte 1 — Chave da API do App Store Connect (serve para iOS **e** macOS)

Uma só chave cobre o upload do iOS no TestFlight **e** a notarização do macOS.

1. App Store Connect → **Users and Access** → aba **Integrations / Keys** → **Generate API Key**.
2. Papel (role): **Admin** ou **App Manager**.
3. Baixe o arquivo **`.p8`** — atenção: ele só pode ser baixado **uma vez**.
4. Anote o **Key ID** e o **Issuer ID** (ficam nessa mesma tela).

➡️ Isso vira os secrets `APPSTORE_API_KEY_ID`, `APPSTORE_API_ISSUER_ID`,
`APPSTORE_API_PRIVATE_KEY_BASE64`.

---

## Parte 2 — iOS (TestFlight)

1. **Team ID** da conta (10 caracteres, ex.: `AB12CD34EF`). Fica em Membership no portal.
2. **App ID / Bundle Identifier**: registrar no portal Developer o id **`br.com.grupond.admin`**.
   - Se preferir outro id, me avise que eu troco no projeto — tem que bater exatamente
     com o provisioning profile.
3. **Certificado de Distribuição** (*Apple Distribution*): criar no portal/Xcode,
   instalar no Mac e, no **Keychain Access**, exportar como **`.p12`** (com a chave
   privada) definindo uma **senha**.
4. **Provisioning profile** do tipo **App Store** para esse App ID: baixar o
   **`.mobileprovision`** e **anotar o nome** do profile (como aparece no portal).
5. **App record no App Store Connect**: criar o app com o bundle id `br.com.grupond.admin`
   e nome **"Admin GrupoND"**.

➡️ Secrets: `IOS_TEAM_ID`, `IOS_DIST_CERT_P12_BASE64`, `IOS_DIST_CERT_PASSWORD`,
`IOS_PROVISIONING_PROFILE_BASE64`, `IOS_PROVISIONING_PROFILE_NAME`.

---

## Parte 3 — macOS (Developer ID + notarização)

1. **Certificado "Developer ID Application"**: no Xcode → *Settings → Accounts → (time)
   → Manage Certificates → + → Developer ID Application*. Depois, no **Keychain Access**,
   botão direito no certificado → **Export** → formato **`.p12`** → defina uma **senha**.

A notarização usa a **mesma chave da Parte 1** — não precisa de mais nada.

➡️ Secrets: `MAC_DEV_ID_CERT_P12_BASE64`, `MAC_DEV_ID_CERT_PASSWORD`.

---

## Como converter os arquivos para base64

Os `.p12`, `.p8` e `.mobileprovision` entram como texto base64. No Mac:

```
base64 -i arquivo.p12 -o saida.txt
```

e use o conteúdo de `saida.txt`.

---

## Tabela final — o que entregar

Esses valores viram **secrets do repositório** em
GitHub → *Settings → Secrets and variables → Actions → New repository secret*.
Se você não tiver acesso ao repositório, **me entregue os arquivos/valores** que eu
cadastro.

| Secret | Conteúdo | Usado em |
|---|---|---|
| `APPSTORE_API_KEY_ID` | Key ID da API | iOS + macOS |
| `APPSTORE_API_ISSUER_ID` | Issuer ID da API | iOS + macOS |
| `APPSTORE_API_PRIVATE_KEY_BASE64` | o `.p8` em base64 | iOS + macOS |
| `IOS_TEAM_ID` | Team ID (texto) | iOS |
| `IOS_DIST_CERT_P12_BASE64` | cert *Apple Distribution* (.p12) em base64 | iOS |
| `IOS_DIST_CERT_PASSWORD` | senha do .p12 do iOS | iOS |
| `IOS_PROVISIONING_PROFILE_BASE64` | o `.mobileprovision` em base64 | iOS |
| `IOS_PROVISIONING_PROFILE_NAME` | nome do profile (texto) | iOS |
| `MAC_DEV_ID_CERT_P12_BASE64` | cert *Developer ID Application* (.p12) em base64 | macOS |
| `MAC_DEV_ID_CERT_PASSWORD` | senha do .p12 do macOS | macOS |

---

## Depois que os secrets estiverem cadastrados

- **iOS:** Actions → **Build GrupoND iOS (IPA)** → *Run workflow* → marcar
  **`upload_testflight`**. Ao terminar, o build aparece em **App Store Connect →
  TestFlight** (alguns minutos de processamento); adicione os testers (time de TI).
- **macOS:** Actions → **Build GrupoND macOS Versions** → *Run workflow*. Os `.dmg` já
  saem **assinados + notarizados** (abrem sem aviso).

Sem os secrets, os dois workflows continuam rodando em modo "sem assinatura" (iOS gera
IPA que não instala; macOS gera `.dmg` ad-hoc que pede botão direito → "Abrir").

---

## Pendências que dependem do Grupo ND (não do Erik)

- **Ícone:** o app iOS ainda usa o ícone padrão do RustDesk. O marketing precisa passar
  um **PNG 1024×1024 sem transparência** do símbolo ND — a Apple **exige** ícone próprio
  na revisão. (Me manda que eu gero o `AppIcon` e commito.)
- **Bundle id:** confirmar `br.com.grupond.admin` ou definir outro.

## Observações técnicas

- iOS: variante única **admin/controlador** (no iOS não existe o papel "atendimento"/
  controlado — a Apple não deixa controlar um iPhone remotamente).
- macOS: o `.dmg` **Intel** roda em Macs **Apple Silicon** via **Rosetta 2**, então dá
  pra cobrir todos os Macs mesmo que o build ARM nativo demore na fila de runners.
- Primeira rodada assinada costuma pedir um ajuste fino (nome do profile no iOS, ou algum
  binário aninhado na notarização do macOS). Se travar, me manda o log do passo que
  falhou que eu corrijo rápido.
