package com.fzlsoft.contatemeantes.login

import com.fzlsoft.contatemeantes.MainDispatcherRule
import com.fzlsoft.contatemeantes.R
import com.fzlsoft.contatemeantes.login.data.AuthRepository
import com.fzlsoft.contatemeantes.login.data.LoginResult
import com.fzlsoft.contatemeantes.login.data.User
import kotlinx.coroutines.CompletableDeferred
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

/**
 * ESTE ARQUIVO É O ARGUMENTO A FAVOR DO MVVM.
 *
 * São testes de regra de negócio de uma tela de login rodando na JVM do PC:
 * sem emulador, sem device, sem inflar layout, em milissegundos. Isso só é
 * possível porque o LoginViewModel não conhece nada de Android UI e porque o
 * repositório entra por injeção de dependência (parâmetro do construtor).
 */
class LoginViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    // --- dublês de teste ---------------------------------------------------

    /** Repositório falso que responde na hora, com o resultado que o teste quiser. */
    private class FakeRepository(private val result: LoginResult) : AuthRepository {
        var receivedEmail: String? = null
        var receivedPassword: String? = null
        var callCount = 0

        override suspend fun login(email: String, password: String): LoginResult {
            callCount++
            receivedEmail = email
            receivedPassword = password
            return result
        }
    }

    /** Repositório que fica pendurado até o teste liberar — para observar o loading. */
    private class PendingRepository : AuthRepository {
        val gate = CompletableDeferred<LoginResult>()
        override suspend fun login(email: String, password: String): LoginResult = gate.await()
    }

    private val user = User(id = "1", email = "professor@fzlsoft.com", displayName = "Wagner")

    private fun viewModelWith(result: LoginResult) = LoginViewModel(FakeRepository(result))

    // --- estado inicial ----------------------------------------------------

    @Test
    fun `estado inicial esta vazio e o botao desabilitado`() {
        val state = viewModelWith(LoginResult.Success(user)).uiState.value

        assertEquals("", state.email)
        assertEquals("", state.password)
        assertFalse(state.isLoading)
        assertFalse(state.isSubmitEnabled)
        assertNull(state.loggedInUser)
    }

    @Test
    fun `botao habilita quando email e senha estao preenchidos`() {
        val vm = viewModelWith(LoginResult.Success(user))

        vm.onEmailChange("professor@fzlsoft.com")
        assertFalse("so o email nao basta", vm.uiState.value.isSubmitEnabled)

        vm.onPasswordChange("123456")
        assertTrue(vm.uiState.value.isSubmitEnabled)
    }

    // --- validação ---------------------------------------------------------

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

    @Test
    fun `senha curta e rejeitada`() {
        val vm = viewModelWith(LoginResult.Success(user))

        vm.onEmailChange("professor@fzlsoft.com")
        vm.onPasswordChange("123")
        vm.onLoginClick()

        assertEquals(R.string.login_error_password_short, vm.uiState.value.passwordError)
    }

    @Test
    fun `campos vazios geram os dois erros de uma vez`() {
        val vm = viewModelWith(LoginResult.Success(user))

        vm.onLoginClick()

        assertEquals(R.string.login_error_email_empty, vm.uiState.value.emailError)
        assertEquals(R.string.login_error_password_empty, vm.uiState.value.passwordError)
    }

    @Test
    fun `digitar de novo limpa o erro do campo`() {
        val vm = viewModelWith(LoginResult.Success(user))

        vm.onLoginClick()
        assertEquals(R.string.login_error_email_empty, vm.uiState.value.emailError)

        vm.onEmailChange("p")
        assertNull(vm.uiState.value.emailError)
    }

    // --- login com sucesso -------------------------------------------------

    @Test
    fun `login valido preenche o usuario logado`() {
        val vm = viewModelWith(LoginResult.Success(user))

        vm.onEmailChange("professor@fzlsoft.com")
        vm.onPasswordChange("123456")
        vm.onLoginClick()

        val state = vm.uiState.value
        assertEquals(user, state.loggedInUser)
        assertFalse(state.isLoading)
        assertNull(state.loginError)
    }

    @Test
    fun `o email vai para o repositorio sem espacos nas pontas`() {
        val repository = FakeRepository(LoginResult.Success(user))
        val vm = LoginViewModel(repository)

        vm.onEmailChange("  professor@fzlsoft.com  ")
        vm.onPasswordChange("123456")
        vm.onLoginClick()

        assertEquals("professor@fzlsoft.com", repository.receivedEmail)
        assertEquals("a senha NAO pode ser alterada", "123456", repository.receivedPassword)
    }

    @Test
    fun `onNavigationHandled evita navegar duas vezes`() {
        val vm = viewModelWith(LoginResult.Success(user))

        vm.onEmailChange("professor@fzlsoft.com")
        vm.onPasswordChange("123456")
        vm.onLoginClick()
        assertEquals(user, vm.uiState.value.loggedInUser)

        vm.onNavigationHandled()
        assertNull(vm.uiState.value.loggedInUser)
    }

    // --- login com falha ---------------------------------------------------

    @Test
    fun `credencial invalida vira mensagem de erro e nao navega`() {
        val vm = viewModelWith(LoginResult.InvalidCredentials)

        vm.onEmailChange("professor@fzlsoft.com")
        vm.onPasswordChange("senhaerrada")
        vm.onLoginClick()

        val state = vm.uiState.value
        assertEquals(R.string.login_error_invalid, state.loginError)
        assertNull(state.loggedInUser)
        assertFalse(state.isLoading)
    }

    @Test
    fun `erro de rede vira a mensagem de rede`() {
        val vm = viewModelWith(LoginResult.NetworkError("timeout"))

        vm.onEmailChange("professor@fzlsoft.com")
        vm.onPasswordChange("123456")
        vm.onLoginClick()

        assertEquals(R.string.login_error_network, vm.uiState.value.loginError)
    }

    @Test
    fun `tentar de novo depois de errar limpa a mensagem anterior`() {
        val vm = viewModelWith(LoginResult.InvalidCredentials)

        vm.onEmailChange("professor@fzlsoft.com")
        vm.onPasswordChange("senhaerrada")
        vm.onLoginClick()
        assertEquals(R.string.login_error_invalid, vm.uiState.value.loginError)

        vm.onPasswordChange("outrasenha")
        assertNull(vm.uiState.value.loginError)
    }

    // --- estado de carregamento -------------------------------------------

    @Test
    fun `fica carregando enquanto o repositorio nao responde`() {
        val repository = PendingRepository()
        val vm = LoginViewModel(repository)

        vm.onEmailChange("professor@fzlsoft.com")
        vm.onPasswordChange("123456")
        vm.onLoginClick()

        assertTrue("deveria estar carregando", vm.uiState.value.isLoading)
        assertFalse("o botao trava durante o loading", vm.uiState.value.isSubmitEnabled)

        repository.gate.complete(LoginResult.Success(user))

        assertFalse(vm.uiState.value.isLoading)
        assertEquals(user, vm.uiState.value.loggedInUser)
    }
}
