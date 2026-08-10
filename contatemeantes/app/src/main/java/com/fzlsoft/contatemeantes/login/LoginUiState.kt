package com.fzlsoft.contatemeantes.login

import androidx.annotation.StringRes
import com.fzlsoft.contatemeantes.login.data.User

/**
 * O ESTADO DA TELA, num único objeto imutável.
 *
 * Regra de ouro do MVVM com Compose: a tela inteira é uma FUNÇÃO deste objeto.
 * Dado um LoginUiState, o desenho da tela é sempre o mesmo. Não existe estado
 * escondido dentro de widgets.
 *
 * Repare que os erros são `Int` (@StringRes), e não `String`. Isso é de
 * propósito: o ViewModel NÃO PODE conhecer Context nem Resources, senão ele
 * deixa de ser testável em JVM pura e passa a segurar referência de Activity
 * (vazamento de memória). Quem transforma o id em texto é a tela.
 */
data class LoginUiState(
    val email: String = "",
    val password: String = "",
    val isLoading: Boolean = false,
    @StringRes val emailError: Int? = null,
    @StringRes val passwordError: Int? = null,
    @StringRes val loginError: Int? = null,
    val loggedInUser: User? = null
) {

    /**
     * Estado DERIVADO: não é guardado, é calculado. Guardar isto como um campo
     * separado seria criar uma segunda fonte de verdade que pode divergir dos
     * outros campos — a origem clássica de bug de "botão habilitado na hora errada".
     */
    val isSubmitEnabled: Boolean
        get() = email.isNotBlank() && password.isNotBlank() && !isLoading
}
