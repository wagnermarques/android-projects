package com.fzlsoft.contatemeantes

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import com.fzlsoft.contatemeantes.ui.theme.ContateMeAntesTheme

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val userEmail = intent.getStringExtra(EXTRA_USER_EMAIL)

        setContent {
            ContateMeAntesTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    CounterScreen(userEmail = userEmail)
                }
            }
        }
    }

    companion object {
        const val EXTRA_USER_EMAIL = "extra_user_email"
    }
}

@Composable
fun CounterScreen(userEmail: String? = null, modifier: Modifier = Modifier) {
    // rememberSaveable survives configuration changes (rotation), the same way
    // onSaveInstanceState did in the View version of this screen.
    var clicks by rememberSaveable { mutableIntStateOf(0) }

    Column(
        modifier = modifier
            .fillMaxSize()
            .padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        Text(
            text = stringResource(R.string.app_name),
            style = MaterialTheme.typography.headlineMedium
        )
        if (userEmail != null) {
            Text(
                text = stringResource(R.string.main_welcome, userEmail),
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.padding(top = 8.dp)
            )
        }
        Text(
            text = stringResource(R.string.counter_format, clicks),
            style = MaterialTheme.typography.bodyLarge,
            modifier = Modifier.padding(top = 8.dp)
        )
        Button(
            onClick = { clicks++ },
            modifier = Modifier.padding(top = 24.dp)
        ) {
            Text(text = stringResource(R.string.button_label))
        }
    }
}

@Preview(showBackground = true)
@Composable
fun CounterScreenPreview() {
    ContateMeAntesTheme {
        CounterScreen(userEmail = "professor@fzlsoft.com")
    }
}
