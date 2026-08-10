package com.fzlsoft.contatemeantes.login.data

/**
 * CAMADA MODEL.
 *
 * O resultado possível de uma tentativa de login.
 *
 * Usamos uma `sealed interface` em vez de devolver `User?` (nulo = falhou)
 * porque assim o compilador obriga o ViewModel a tratar TODOS os casos no
 * `when`. Se amanhã alguém adicionar `AccountLocked` aqui, o projeto para de
 * compilar até que o novo caso seja tratado — o erro aparece em tempo de
 * compilação, não na mão do usuário.
 */
sealed interface LoginResult {

    data class Success(val user: User) : LoginResult

    data object InvalidCredentials : LoginResult

    data class NetworkError(val cause: String) : LoginResult
}
