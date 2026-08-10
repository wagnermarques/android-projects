package com.fzlsoft.contatemeantes.login

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.fzlsoft.contatemeantes.R
import com.fzlsoft.contatemeantes.login.data.AuthRepository
import com.fzlsoft.contatemeantes.login.data.FakeAuthRepository
import com.fzlsoft.contatemeantes.login.data.LoginResult
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/**
 * CAMADA VIEWMODEL.
 *
 * Responsabilidades:
 *  1. guardar o estado da tela e sobreviver à rotação do aparelho;
 *  2. validar a entrada do usuário;
 *  3. conversar com o Model (AuthRepository).
 *
 * O que ele NÃO faz (e não pode fazer):
 *  - importar android.widget, android.view ou androidx.compose.ui;
 *  - guardar Context, Activity ou View;
 *  - navegar para outra tela por conta própria.
 *
 * Confira os imports lá em cima: não há NENHUM import de UI. É por isso que a
 * classe roda num teste JUnit comum, na JVM do seu PC, sem emulador.
 */
class LoginViewModel(
    private val repository: AuthRepository = FakeAuthRepository()
) : ViewModel() {

    // Mutável e PRIVADO: só o ViewModel escreve.
    private val _uiState = MutableStateFlow(LoginUiState())

    // Imutável e público: a tela só lê. Fluxo de dados em uma direção só.
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    // --- Eventos vindos da tela -------------------------------------------

    fun onEmailChange(newEmail: String) {
        // update {} garante leitura-e-escrita atômica do estado.
        _uiState.update { it.copy(email = newEmail, emailError = null, loginError = null) }
    }

    fun onPasswordChange(newPassword: String) {
        _uiState.update { it.copy(password = newPassword, passwordError = null, loginError = null) }
    }

    fun onLoginClick() {
        if (!validate()) return

        // viewModelScope é cancelado automaticamente quando o ViewModel morre,
        // então a corrotina nunca sobrevive à tela que a originou.
        viewModelScope.launch {
            _uiState.update { it.copy(isLoading = true, loginError = null) }

            val state = _uiState.value
            val result = repository.login(state.email.trim(), state.password)

            // O `when` sobre a sealed interface: o compilador exige todos os casos.
            when (result) {
                is LoginResult.Success ->
                    _uiState.update { it.copy(isLoading = false, loggedInUser = result.user) }

                LoginResult.InvalidCredentials ->
                    _uiState.update { it.copy(isLoading = false, loginError = R.string.login_error_invalid) }

                is LoginResult.NetworkError ->
                    _uiState.update { it.copy(isLoading = false, loginError = R.string.login_error_network) }
            }
        }
    }

    /** Chamado pela tela depois de já ter navegado, para não navegar duas vezes. */
    fun onNavigationHandled() {
        _uiState.update { it.copy(loggedInUser = null) }
    }

    // --- Regras de negócio -------------------------------------------------

    private fun validate(): Boolean {
        val state = _uiState.value

        val emailError = when {
            state.email.isBlank() -> R.string.login_error_email_empty
            !state.email.contains("@") -> R.string.login_error_email_invalid
            else -> null
        }

        val passwordError = when {
            state.password.isBlank() -> R.string.login_error_password_empty
            state.password.length < MIN_PASSWORD_LENGTH -> R.string.login_error_password_short
            else -> null
        }

        _uiState.update { it.copy(emailError = emailError, passwordError = passwordError) }

        return emailError == null && passwordError == null
    }

    companion object {
        const val MIN_PASSWORD_LENGTH = 6
    }
}
