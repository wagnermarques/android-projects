package com.fzlsoft.contatemeantes.login.data

import kotlinx.coroutines.delay

/**
 * CAMADA MODEL — o contrato.
 *
 * O ViewModel depende DESTA INTERFACE, e não da implementação concreta.
 * É isso que permite, no teste, entregar um repositório falso que responde
 * na hora, sem rede e sem esperar 800 ms.
 *
 * `suspend` = função que pode demorar e precisa ser chamada de dentro de uma
 * corrotina. Quem chama não trava a thread principal enquanto espera.
 */
interface AuthRepository {

    suspend fun login(email: String, password: String): LoginResult
}

/**
 * Implementação de mentira, só para a aula: nenhum servidor é contatado.
 *
 * Num app real esta classe faria uma chamada Retrofit/Ktor, consultaria o
 * Firebase ou leria um banco local. O importante é que, ao trocar esta
 * implementação, NEM O VIEWMODEL NEM A TELA precisam mudar uma linha.
 */
class FakeAuthRepository : AuthRepository {

    override suspend fun login(email: String, password: String): LoginResult {
        // Simula a latência de uma chamada de rede.
        delay(800)

        return if (email == VALID_EMAIL && password == VALID_PASSWORD) {
            LoginResult.Success(
                User(id = "1", email = email, displayName = "Professor Wagner")
            )
        } else {
            LoginResult.InvalidCredentials
        }
    }

    companion object {
        const val VALID_EMAIL = "professor@fzlsoft.com"
        const val VALID_PASSWORD = "123456"
    }
}
