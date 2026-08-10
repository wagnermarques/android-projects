package com.fzlsoft.contatemeantes.login

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.fzlsoft.contatemeantes.MainActivity
import com.fzlsoft.contatemeantes.ui.theme.ContateMeAntesTheme

/**
 * A Activity aqui é só a MOLDURA: ela cria a janela e liga o ViewModel na tela.
 * Toda a lógica está no LoginViewModel; todo o desenho está no LoginScreen.
 */
class LoginActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            ContateMeAntesTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    LoginRoute(
                        onLoginSuccess = { email ->
                            startActivity(
                                Intent(this, MainActivity::class.java)
                                    .putExtra(MainActivity.EXTRA_USER_EMAIL, email)
                            )
                            finish()
                        }
                    )
                }
            }
        }
    }
}

/**
 * O "route" é a peça que conhece o ViewModel; o LoginScreen não conhece.
 *
 * Essa separação é o que mantém o LoginScreen testável e previewável: quem
 * depende de ViewModel é esta função fina, e não a tela inteira.
 */
@Composable
fun LoginRoute(
    onLoginSuccess: (String) -> Unit,
    viewModel: LoginViewModel = viewModel()
) {
    // collectAsStateWithLifecycle para de coletar quando o app vai para
    // segundo plano — collectAsState() comum continuaria coletando à toa.
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    // Navegação é EFEITO COLATERAL, não desenho. Por isso mora num
    // LaunchedEffect, e não no corpo do composable: o corpo pode ser
    // reexecutado várias vezes por recomposição, e navegar N vezes seria bug.
    LaunchedEffect(uiState.loggedInUser) {
        val user = uiState.loggedInUser
        if (user != null) {
            onLoginSuccess(user.email)
            viewModel.onNavigationHandled()
        }
    }

    LoginScreen(
        uiState = uiState,
        onEmailChange = viewModel::onEmailChange,
        onPasswordChange = viewModel::onPasswordChange,
        onLoginClick = viewModel::onLoginClick
    )
}
