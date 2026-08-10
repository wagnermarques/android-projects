# ContateMeAntes

Projeto Android nativo em Kotlin com **Jetpack Compose + Material 3**, montado para
abrir sem incompatibilidade na maior parte das versões do Android Studio.

Inclui uma **tela de login didática em MVVM** — ver [`docs/AULA-MVVM.md`](docs/AULA-MVVM.md).
Credenciais de teste: `professor@fzlsoft.com` / `123456`.

## Stack

| Item | Versão | Por quê |
|---|---|---|
| Android Gradle Plugin | 8.2.2 | Suportado do Android Studio Hedgehog (2023.1.1) em diante. Versões mais novas do Studio abrem AGP antigo sem problema; o contrário não é verdade. |
| Gradle | 8.7 | Roda com JDK 8 até 21 (o JDK local é o 21, e o JBR embutido no Studio é 17 ou 21). |
| Kotlin | 1.9.22 | Versão estável e amplamente compatível com AGP 8.2. |
| Compose Compiler | 1.5.10 | **Amarrado ao Kotlin 1.9.22.** Ver aviso abaixo. |
| Compose BOM | 2024.02.02 | Alinha todas as bibliotecas Compose num conjunto testado. |
| compileSdk / targetSdk | 34 | É a única plataforma instalada em `~/Android/Sdk/platforms`. |
| minSdk | 24 | Android 7.0+. |
| Java | 17 (source/target/jvmTarget) | Exigência do AGP 8.x. |
| DSL do Gradle | Groovy (`build.gradle`) | Mais tolerante entre versões do que o Kotlin DSL (`.kts`). |

### ⚠️ Kotlin e Compose Compiler andam juntos

No Kotlin 1.9.x o Compose Compiler é um plugin de compilador preso a **uma versão
exata** do Kotlin. Se você mudar a versão do Kotlin em `build.gradle` (raiz),
precisa mudar `kotlinCompilerExtensionVersion` em `app/build.gradle` na mesma hora,
seguindo o mapa oficial:

<https://developer.android.com/jetpack/androidx/releases/compose-kotlin>

O erro típico de esquecer isso é:

```
This version of the Compose Compiler requires Kotlin version 1.9.22
but you appear to be using Kotlin version X.Y.Z
```

A partir do Kotlin 2.0 esse acoplamento acaba (vira o plugin
`org.jetbrains.kotlin.plugin.compose`), mas isso exigiria Android Studio Koala ou
mais novo — o que subiria o piso de compatibilidade deste projeto.

Outras decisões tomadas pensando em compatibilidade:

- **Sem version catalog** (`libs.versions.toml`). As versões ficam escritas
  direto nos `build.gradle`, fáceis de ler e editar em qualquer IDE.
- **Sem versões dinâmicas** (`+`, `latest.release`): o build resolve igual em
  qualquer máquina e em qualquer Studio.
- **Ícones em vetor (XML)**, sem PNG — o `.gitignore` do repositório pai ignora `*.png`.

## Estrutura

```
contatemeantes/
├── build.gradle              # versões dos plugins (AGP, Kotlin)
├── settings.gradle           # repositórios + módulos
├── gradle.properties
├── gradle/wrapper/           # Gradle 8.7
├── gradlew / gradlew.bat
└── app/
    ├── build.gradle
    ├── proguard-rules.pro
    └── src/
        ├── main/
        │   ├── AndroidManifest.xml
        │   ├── java/com/fzlsoft/contatemeantes/
        │   │   ├── MainActivity.kt        # tela pós-login (contador)
        │   │   ├── login/                 # ← exemplo de MVVM (ver docs/AULA-MVVM.md)
        │   │   │   ├── data/              #   MODEL: User, LoginResult, AuthRepository
        │   │   │   ├── LoginUiState.kt    #   estado da tela num objeto imutável
        │   │   │   ├── LoginViewModel.kt  #   VIEWMODEL: estado + validação
        │   │   │   ├── LoginScreen.kt     #   VIEW: stateless, com 3 previews
        │   │   │   └── LoginActivity.kt   #   moldura que liga as peças
        │   │   └── ui/theme/              # Color.kt, Type.kt, Theme.kt (Material 3)
        │   └── res/{values,drawable,mipmap*}/
        ├── test/                     # LoginViewModelTest (13 testes) + MainDispatcherRule
        └── androidTest/              # testes instrumentados (Espresso + Compose)
```

`applicationId` / `namespace`: `com.fzlsoft.contatemeantes`.

## Como abrir no Android Studio

1. **File → Open** e selecione a pasta `contatemeantes` (a pasta que contém
   `settings.gradle`) — não use "Import Project".
2. O Studio vai gerar `local.properties` com o caminho do SDK. Esse arquivo é
   ignorado pelo git de propósito, porque o caminho muda de máquina para máquina.
3. Se o Studio oferecer o **AGP Upgrade Assistant**, você pode aceitar ou recusar:
   o projeto compila do jeito que está. Se aceitar e ele subir a versão do Kotlin,
   confira o `kotlinCompilerExtensionVersion` (veja o aviso acima).
4. O **@Preview** de `CounterScreenPreview` em `MainActivity.kt` aparece no painel
   de Split/Design.

## Linha de comando

```bash
./gradlew assembleDebug        # gera app/build/outputs/apk/debug/app-debug.apk
./gradlew testDebugUnitTest    # testes locais
./gradlew installDebug         # instala no dispositivo/emulador conectado
./gradlew connectedDebugAndroidTest   # testes instrumentados
```

Se `local.properties` não existir e você estiver fora do Studio, crie:

```
sdk.dir=/home/wgn/Android/Sdk
```

## Status

Nesta máquina (JDK 21 Temurin, SDK 34, build-tools 34.0.0):

- `./gradlew assembleDebug testDebugUnitTest` → **BUILD SUCCESSFUL**, 13 testes, 0 falhas
- `./gradlew assembleRelease` → **BUILD SUCCESSFUL** (inclui `lintVitalRelease`)

Os testes instrumentados (`connectedDebugAndroidTest`) não foram executados —
precisam de um dispositivo ou emulador conectado.
