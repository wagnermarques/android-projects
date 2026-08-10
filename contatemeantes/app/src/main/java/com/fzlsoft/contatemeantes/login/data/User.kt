package com.fzlsoft.contatemeantes.login.data

/**
 * CAMADA MODEL.
 *
 * Um dado puro do domínio da aplicação. Repare que esta classe não sabe que
 * existe tela, Activity, Android ou Compose — ela é Kotlin puro.
 */
data class User(
    val id: String,
    val email: String,
    val displayName: String
)
