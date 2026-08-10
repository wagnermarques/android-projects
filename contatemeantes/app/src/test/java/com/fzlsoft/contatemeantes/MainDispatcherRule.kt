package com.fzlsoft.contatemeantes

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.test.TestDispatcher
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.setMain
import org.junit.rules.TestWatcher
import org.junit.runner.Description

/**
 * `viewModelScope` roda em `Dispatchers.Main`, que no Android é a thread de UI —
 * e ela não existe num teste JUnit comum. Esta regra troca o Main por um
 * dispatcher de teste antes de cada teste e devolve no fim.
 *
 * Sem isso, todo teste de ViewModel falharia com:
 *   "Module with the Main dispatcher had failed to initialize"
 */
@OptIn(ExperimentalCoroutinesApi::class)
class MainDispatcherRule(
    private val dispatcher: TestDispatcher = UnconfinedTestDispatcher()
) : TestWatcher() {

    override fun starting(description: Description) {
        Dispatchers.setMain(dispatcher)
    }

    override fun finished(description: Description) {
        Dispatchers.resetMain()
    }
}
