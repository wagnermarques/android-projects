# Aula: MVVM no Android, na prática

> Material de aula construído em cima do código real da tela de login deste
> projeto (`app/src/main/java/com/fzlsoft/contatemeantes/login/`).
> Cada conceito abaixo aponta para um arquivo que existe e compila.

---

## 1. O problema que o MVVM resolve

Antes de falar da solução, é preciso sentir a dor. Sem MVVM, uma tela de login
vira isto:

```kotlin
// ❌ NÃO FAÇA ISSO — "God Activity"
class LoginActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        botaoEntrar.setOnClickListener {
            val email = campoEmail.text.toString()
            val senha = campoSenha.text.toString()

            if (email.isBlank()) {                       // regra de negócio
                campoEmail.error = "Informe o e-mail"    // + desenho
                return@setOnClickListener
            }

            progressBar.visibility = View.VISIBLE        // + estado
            api.login(email, senha) { usuario ->         // + acesso a dados
                progressBar.visibility = View.GONE
                startActivity(...)                       // + navegação
            }
        }
    }
}
```

Quatro responsabilidades diferentes no mesmo arquivo. As consequências são
concretas, não filosóficas:

| Problema | Por que acontece |
|---|---|
| **Girar o celular apaga tudo** | A Activity é destruída e recriada; o que estava só nela morre junto. |
| **Não dá para testar** | Para testar a regra "e-mail precisa de @" você precisa de um emulador, inflar layout e clicar num botão. |
| **Vazamento de memória** | O callback da API segura a Activity; se a resposta chega depois que o usuário saiu, a Activity morta continua na memória. |
| **Ninguém acha nada** | Regra de negócio, desenho e rede misturados em 400 linhas. |

O MVVM não é burocracia: é a resposta direta a esses quatro problemas.

---

## 2. As três camadas — e onde elas estão neste projeto

**MVVM = Model + View + ViewModel.**

```
app/src/main/java/com/fzlsoft/contatemeantes/login/
│
├── data/                     ←── MODEL      "o que o app sabe"
│   ├── User.kt                    dado puro do domínio
│   ├── LoginResult.kt             os resultados possíveis
│   └── AuthRepository.kt          de onde vêm os dados
│
├── LoginViewModel.kt         ←── VIEWMODEL  "o que o app decide"
├── LoginUiState.kt                o estado da tela num objeto só
│
├── LoginScreen.kt            ←── VIEW       "o que o app mostra"
└── LoginActivity.kt               a moldura que liga as peças
```

### Model — `data/`

O Model não sabe que existe tela. Repare em `User.kt`: é Kotlin puro, sem um
único import do Android.

`AuthRepository.kt` traz o conceito mais importante da camada — o **contrato**:

```kotlin
interface AuthRepository {
    suspend fun login(email: String, password: String): LoginResult
}

class FakeAuthRepository : AuthRepository { /* delay(800), sem servidor */ }
```

O ViewModel depende da **interface**, nunca da implementação. É isso que
permite, amanhã, trocar `FakeAuthRepository` por um que usa Retrofit ou Firebase
**sem tocar numa linha do ViewModel nem da tela**.

### ViewModel — `LoginViewModel.kt`

Guarda o estado, valida a entrada e conversa com o Model.

Abra o arquivo e olhe a **lista de imports**. Não existe nenhum
`android.widget`, `android.view` ou `androidx.compose.ui`. Isso não é
coincidência: é a regra que torna a classe testável na JVM do seu PC.

### View — `LoginScreen.kt`

A tela é **stateless** (sem estado próprio): recebe o estado pronto e devolve
eventos. Repare na assinatura:

```kotlin
@Composable
fun LoginScreen(
    uiState: LoginUiState,              // ⬇ o estado desce
    onEmailChange: (String) -> Unit,    // ⬆ os eventos sobem
    onPasswordChange: (String) -> Unit,
    onLoginClick: () -> Unit,
    modifier: Modifier = Modifier
)
```

Ela não valida nada, não chama repositório, não decide nada. Só desenha.

---

## 3. O fluxo de dados anda em uma direção só

Este é o coração do MVVM moderno. Estado desce, evento sobe — nunca o contrário:

```
        ┌──────────────────────────────────────────────┐
        │                                              │
        │   LoginScreen (View)                         │
        │                                              │
        └──────┬────────────────────────────▲──────────┘
               │                            │
   evento:     │                            │  estado:
   onLoginClick()                           │  LoginUiState
               │                            │  (email, isLoading, erros…)
               ▼                            │
        ┌──────────────────────────────────┴──────────┐
        │                                              │
        │   LoginViewModel                             │
        │   • valida                                   │
        │   • guarda o estado num StateFlow            │
        │                                              │
        └──────┬────────────────────────────▲──────────┘
               │                            │
   chamada:    │                            │  LoginResult
   repository.login(…)                      │  (Success / InvalidCredentials / NetworkError)
               ▼                            │
        ┌──────────────────────────────────┴──────────┐
        │   AuthRepository (Model)                     │
        └──────────────────────────────────────────────┘
```

A tela **nunca** chama o repositório. O ViewModel **nunca** toca num widget.

O mecanismo que faz isso funcionar está em `LoginViewModel.kt`:

```kotlin
// Mutável e PRIVADO: só o ViewModel escreve.
private val _uiState = MutableStateFlow(LoginUiState())

// Imutável e público: a tela só lê.
val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()
```

Esse par `_uiState` / `uiState` é o que impede a tela de alterar o estado por
fora. É uma trava garantida pelo compilador, não uma promessa de boa conduta.

---

## 4. Um estado só, num objeto só

Olhe `LoginUiState.kt`:

```kotlin
data class LoginUiState(
    val email: String = "",
    val password: String = "",
    val isLoading: Boolean = false,
    @StringRes val emailError: Int? = null,
    @StringRes val passwordError: Int? = null,
    @StringRes val loginError: Int? = null,
    val loggedInUser: User? = null
)
```

Duas decisões merecem explicação em sala:

### Por que um `data class` só, e não seis variáveis soltas?

Porque **a tela inteira é uma função deste objeto**. Dado um `LoginUiState`, o
desenho é sempre o mesmo. Com variáveis soltas, é possível cair em combinações
impossíveis — `isLoading = true` **e** `loginError != null` ao mesmo tempo. Com
um objeto único atualizado via `copy()`, cada mudança produz um estado completo
e coerente.

### Por que os erros são `Int` e não `String`?

```kotlin
@StringRes val emailError: Int? = null   // ✅
val emailError: String? = null           // ❌
```

Para produzir uma `String` traduzida, o ViewModel precisaria de `Context`. E
`Context` no ViewModel significa duas coisas ruins: vazamento de memória
(ele vive mais que a Activity) e fim da testabilidade em JVM pura.

Então o ViewModel devolve o **ID** do recurso e a tela resolve o texto:

```kotlin
// ViewModel:
_uiState.update { it.copy(emailError = R.string.login_error_email_invalid) }

// View:
supportingText = uiState.emailError?.let { { Text(stringResource(it)) } }
```

Bônus: o app continua funcionando em qualquer idioma, de graça.

### Estado derivado não se guarda, se calcula

```kotlin
val isSubmitEnabled: Boolean
    get() = email.isNotBlank() && password.isNotBlank() && !isLoading
```

Se `isSubmitEnabled` fosse um campo guardado, ele poderia divergir dos outros —
a origem clássica do bug "o botão ficou habilitado na hora errada". Como é
calculado, é impossível ficar dessincronizado.

---

## 5. Acompanhando um clique, do início ao fim

O aluno precisa ver o caminho completo uma vez. Este é o clique em **Entrar**:

**1.** O usuário toca no botão. `LoginScreen` só avisa:
```kotlin
Button(onClick = onLoginClick, enabled = uiState.isSubmitEnabled) { … }
```

**2.** `LoginActivity` amarrou esse evento ao ViewModel:
```kotlin
LoginScreen(onLoginClick = viewModel::onLoginClick, …)
```

**3.** O ViewModel valida **antes** de gastar rede:
```kotlin
fun onLoginClick() {
    if (!validate()) return
    …
}
```

**4.** Se passou, sobe o `isLoading` e chama o Model dentro do `viewModelScope`:
```kotlin
viewModelScope.launch {
    _uiState.update { it.copy(isLoading = true, loginError = null) }
    val result = repository.login(state.email.trim(), state.password)
```

**5.** O `when` sobre a `sealed interface` trata todos os casos — e o compilador
verifica isso:
```kotlin
    when (result) {
        is LoginResult.Success ->
            _uiState.update { it.copy(isLoading = false, loggedInUser = result.user) }
        LoginResult.InvalidCredentials ->
            _uiState.update { it.copy(isLoading = false, loginError = R.string.login_error_invalid) }
        is LoginResult.NetworkError ->
            _uiState.update { it.copy(isLoading = false, loginError = R.string.login_error_network) }
    }
}
```

**6.** O `StateFlow` emite o novo estado, o Compose recompõe, a tela se redesenha
sozinha. **Ninguém chamou `setText()` ou `progressBar.visibility`.** A tela é uma
função do estado; mudou o estado, mudou a tela.

---

## 6. Por que girar o celular não perde mais nada

Quando o aparelho gira, o Android **destrói e recria a Activity**. O ViewModel
não: ele é guardado pelo `ViewModelStore`, que sobrevive à recriação e só é
limpo quando a tela sai de vez (`onCleared()`).

```
Activity #1  ──── girou ────►  destruída
                                            ViewModel  ◄── continua vivo,
Activity #2  ◄─── recriada ────                            com email, senha
     │                                                     e isLoading intactos
     └──── pega o MESMO ViewModel ────────────►
```

É por isso que `viewModel()` em `LoginActivity.kt` devolve a mesma instância
antes e depois da rotação — e o usuário não perde o que já digitou.

O `viewModelScope` completa a proteção: ele é cancelado automaticamente em
`onCleared()`. A corrotina do login **nunca** sobrevive à tela que a criou, o
que elimina a classe de vazamento de memória do exemplo ruim da seção 1.

---

## 7. Navegação é efeito colateral, não desenho

Um detalhe que quase todo aluno erra na primeira vez. Em `LoginActivity.kt`:

```kotlin
LaunchedEffect(uiState.loggedInUser) {
    val user = uiState.loggedInUser
    if (user != null) {
        onLoginSuccess(user.email)
        viewModel.onNavigationHandled()
    }
}
```

Por que não simplesmente `if (uiState.loggedInUser != null) startActivity(...)`
no corpo do composable? Porque **o corpo de um composable pode rodar várias
vezes** (é isso que recomposição significa). Navegar de dentro dele abriria a
tela seguinte N vezes.

`LaunchedEffect(chave)` só executa quando a chave muda. E `onNavigationHandled()`
zera o `loggedInUser` depois de navegar, para que uma recomposição posterior não
dispare a navegação de novo.

---

## 8. A prova real: os testes

Tudo acima é teoria até você rodar isto:

```bash
./gradlew testDebugUnitTest
```

```
13 testes, 0 falhas — em milissegundos, sem emulador
```

Abra `app/src/test/java/com/fzlsoft/contatemeantes/login/LoginViewModelTest.kt`.
São testes de regra de negócio de uma tela de login rodando na JVM do PC. Isso é
**impossível** com a "God Activity" da seção 1.

O teste mais didático é este:

```kotlin
@Test
fun `email sem arroba e rejeitado sem chamar o repositorio`() {
    val repository = FakeRepository(LoginResult.Success(user))
    val vm = LoginViewModel(repository)

    vm.onEmailChange("professor")
    vm.onPasswordChange("123456")
    vm.onLoginClick()

    assertEquals(R.string.login_error_email_invalid, vm.uiState.value.emailError)
    assertEquals("nao pode bater no repositorio com entrada invalida", 0, repository.callCount)
}
```

Ele verifica uma regra de negócio *e* uma garantia de eficiência (não gastar
rede com entrada inválida), sem tela nenhuma.

Duas peças tornam isso possível:

**Injeção de dependência pelo construtor.** O ViewModel recebe o repositório em
vez de criá-lo:
```kotlin
class LoginViewModel(
    private val repository: AuthRepository = FakeAuthRepository()
) : ViewModel()
```
O valor padrão deixa o app funcionar sem configuração; o parâmetro deixa o teste
injetar um dublê. (Num app de produção esse padrão vira Hilt ou Koin.)

**`MainDispatcherRule`.** `viewModelScope` roda em `Dispatchers.Main`, que é a
thread de UI e não existe num teste JUnit. A regra em
`app/src/test/java/com/fzlsoft/contatemeantes/MainDispatcherRule.kt` troca o
Main por um dispatcher de teste. Sem ela, todo teste falharia com
`Module with the Main dispatcher had failed to initialize`.

E tem o teste do estado de carregamento, que usa um repositório que fica
pendurado de propósito:

```kotlin
@Test
fun `fica carregando enquanto o repositorio nao responde`() {
    val repository = PendingRepository()      // trava até o teste liberar
    val vm = LoginViewModel(repository)
    …
    vm.onLoginClick()
    assertTrue(vm.uiState.value.isLoading)    // travado: está carregando
    repository.gate.complete(LoginResult.Success(user))
    assertFalse(vm.uiState.value.isLoading)   // liberou: terminou
}
```

Testar "aparece o spinner enquanto carrega" sem emulador, de forma determinística
e em milissegundos. Esse é o retorno do investimento no MVVM.

---

## 9. As cinco regras, resumidas

1. **A View não decide nada.** Recebe estado, emite evento.
2. **O ViewModel não conhece Android UI.** Se você precisou importar
   `android.widget` ou `Context` no ViewModel, algo está no lugar errado.
3. **O estado é um objeto imutável só**, atualizado com `copy()`.
4. **O Model é dono dos dados**, e é acessado por trás de uma interface.
5. **Estado desce, evento sobe.** Sempre.

### Os erros clássicos

| ❌ Erro | ✅ Correto |
|---|---|
| `Context` ou `Activity` dentro do ViewModel | Passar só os dados; devolver `@StringRes Int` |
| `MutableStateFlow` público | `MutableStateFlow` privado + `asStateFlow()` público |
| Validação dentro do `@Composable` | Validação no ViewModel |
| `startActivity` no corpo do composable | `LaunchedEffect` + callback |
| Guardar `isSubmitEnabled` como campo | Calcular com `get()` |
| ViewModel criando o repositório com `new` | Receber por construtor |

---

## 10. Exercícios

1. **Fácil.** Acrescente um campo "lembrar de mim" (`Checkbox`). Onde o
   `rememberMe` mora: no `LoginUiState` ou num `remember` da tela? Justifique.
2. **Fácil.** Faça a senha exigir pelo menos um número. Escreva o teste
   **antes** de escrever a validação.
3. **Médio.** Crie um botão de olho para mostrar/esconder a senha. Pergunta de
   discussão: esse estado é do ViewModel ou da tela? (Dica: ele sobrevive à
   rotação? Ele é regra de negócio?)
4. **Médio.** Faça o `FakeAuthRepository` devolver `LoginResult.NetworkError`
   quando o e-mail for `offline@fzlsoft.com`. O teste
   `erro de rede vira a mensagem de rede` já existe — ele passa?
5. **Difícil.** O `LoginUiState` se perde se o processo for morto pelo sistema
   (diferente de rotação). Pesquise `SavedStateHandle` e faça o e-mail digitado
   sobreviver também a isso.
6. **Difícil.** Substitua as duas Activities por uma só com Navigation Compose,
   mantendo o ViewModel e a tela **sem nenhuma alteração**. Se você precisou
   mudar o `LoginViewModel`, a separação de camadas não estava boa.

---

## Como rodar

```bash
cd contatemeantes
./gradlew testDebugUnitTest    # 13 testes do ViewModel, sem emulador
./gradlew installDebug         # instala no aparelho/emulador
```

Credenciais de teste: **professor@fzlsoft.com** / **123456**
