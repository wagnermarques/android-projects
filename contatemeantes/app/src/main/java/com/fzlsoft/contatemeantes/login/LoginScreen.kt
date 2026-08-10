package com.fzlsoft.contatemeantes.login

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.fzlsoft.contatemeantes.R
import com.fzlsoft.contatemeantes.ui.theme.ContateMeAntesTheme

/**
 * CAMADA VIEW.
 *
 * Esta função é "burra" de propósito (stateless): ela recebe o estado pronto e
 * devolve eventos. Não decide nada, não valida nada, não chama repositório.
 *
 * Como ela não depende de ViewModel, dá para renderizar QUALQUER situação no
 * @Preview — carregando, com erro, vazia — só montando o LoginUiState na mão.
 * Veja os previews no fim do arquivo.
 */
@Composable
fun LoginScreen(
    uiState: LoginUiState,
    onEmailChange: (String) -> Unit,
    onPasswordChange: (String) -> Unit,
    onLoginClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = stringResource(R.string.login_title),
            style = MaterialTheme.typography.headlineMedium
        )

        Text(
            text = stringResource(R.string.login_subtitle),
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(top = 8.dp, bottom = 32.dp)
        )

        OutlinedTextField(
            value = uiState.email,
            onValueChange = onEmailChange,
            label = { Text(stringResource(R.string.login_email_label)) },
            singleLine = true,
            isError = uiState.emailError != null,
            supportingText = uiState.emailError?.let { { Text(stringResource(it)) } },
            keyboardOptions = KeyboardOptions(
                keyboardType = KeyboardType.Email,
                imeAction = ImeAction.Next
            ),
            modifier = Modifier.fillMaxWidth()
        )

        OutlinedTextField(
            value = uiState.password,
            onValueChange = onPasswordChange,
            label = { Text(stringResource(R.string.login_password_label)) },
            singleLine = true,
            isError = uiState.passwordError != null,
            supportingText = uiState.passwordError?.let { { Text(stringResource(it)) } },
            visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(
                keyboardType = KeyboardType.Password,
                imeAction = ImeAction.Done
            ),
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 8.dp)
        )

        // O erro de login (credencial errada) é diferente do erro de campo:
        // ele vem do repositório, não da validação local.
        if (uiState.loginError != null) {
            Text(
                text = stringResource(uiState.loginError),
                color = MaterialTheme.colorScheme.error,
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(top = 16.dp)
            )
        }

        Button(
            onClick = onLoginClick,
            enabled = uiState.isSubmitEnabled,
            modifier = Modifier
                .fillMaxWidth()
                .padding(top = 24.dp)
        ) {
            if (uiState.isLoading) {
                CircularProgressIndicator(
                    modifier = Modifier.height(20.dp),
                    strokeWidth = 2.dp,
                    color = MaterialTheme.colorScheme.onPrimary
                )
            } else {
                Text(stringResource(R.string.login_button))
            }
        }

        Text(
            text = stringResource(R.string.login_hint),
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.padding(top = 24.dp)
        )
    }
}

// --- Previews: o mesmo composable, três estados diferentes -----------------

@Preview(showBackground = true, name = "Vazio")
@Composable
private fun LoginScreenEmptyPreview() {
    ContateMeAntesTheme {
        LoginScreen(
            uiState = LoginUiState(),
            onEmailChange = {},
            onPasswordChange = {},
            onLoginClick = {}
        )
    }
}

@Preview(showBackground = true, name = "Carregando")
@Composable
private fun LoginScreenLoadingPreview() {
    ContateMeAntesTheme {
        LoginScreen(
            uiState = LoginUiState(
                email = "professor@fzlsoft.com",
                password = "123456",
                isLoading = true
            ),
            onEmailChange = {},
            onPasswordChange = {},
            onLoginClick = {}
        )
    }
}

@Preview(showBackground = true, name = "Com erro")
@Composable
private fun LoginScreenErrorPreview() {
    ContateMeAntesTheme {
        LoginScreen(
            uiState = LoginUiState(
                email = "aluno",
                password = "123",
                emailError = R.string.login_error_email_invalid,
                passwordError = R.string.login_error_password_short,
                loginError = R.string.login_error_invalid
            ),
            onEmailChange = {},
            onPasswordChange = {},
            onLoginClick = {}
        )
    }
}
