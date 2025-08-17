// Complexidade de Algoritmos

// Notacao Big O (Tempo e Espaco/Entrada)
// Quanto maior a entrada, mais tempo uma funcao O(n2) leva para executar em relacao a O(n).
// No big o a entrada de dados representado pela letra N.

// Explicacao
// Imagine um grafico com Eixo X e Y onde X = Tempo e Y = Tamanho da entrada
// Se eu rodo uma funcao que tem O(1) = constante, entao o Tempo dela vai ser sempre o mesmo independente do tamanho.
// O(1) -> Independente do valor/tamanho de entrada o tempo de execucao sera sempre o mesmo.
// O(n) -> Se eu faco um loop e imprimo o valor atual do loop de 0 a 100000 para cada valor tem um tempo diferente, ou seja, linear. conforme o numero aumenta(tamanho da entrada) o tempo de execucao aumenta proporcionalmente.
// Ex.: se o input for 10 o tempo de execucao vai ter custo 10 e se o numero for 20 que e o dobro o custo vai ser 20 tembem.



// Complexidades:
// O(1) -> O(n2) = Constante (Melhor opcao de todas) 
// O(log n) -> O(n3) = N ao cubo - quadratica,
// O(n) -> O(2n)
// O(n log n) -> O(n !) = N Fatorial (Mais complexa de todas)

// 1s -> 10^8 (10 a oitava) = em media em C++ conseguimos executar cerca de 10 a oitava passos por segundo.
// entao se eu tenho uma funcao que o tamanho da entrada seria 10 a sexta (10^6), se o codigo tem que rodar a 1s no maximo:
// Entrada = 10^6 = 10 a sexta
// Porem a complexidade da nossa funcao seria de N^2 = n ao quadrado = O(n2).
// Entao n = 10^6
// Se O(10^6^2) = 10(^12) = maior que 1s pois 1s roda (10^8) = minha funcao nunca vou rodar abaixo de 1s.
// apenas uma funcao linear O(n) seria capaz de rodar em 1s ou menos. que ai seria O(10^6) = menor que 1s pois 1s roda (10^8) operacoes.

// 3 Passos para calcular a complexidade:
// 1 - Levar em consideracao apenas as repeticoes do codigo.
// 2 - Verificar a complexidade das funcoes/metodos proprios da linguagem (se utilizado)
// 3 - Ignorar constantes e utilizar o termo de maior grau.
// N = Tamanho do input(entrada)
bool exemplo1(vector<int> v, int X) {
    int tamanho = v.size(); // Tamanho = N, size = O(1) = constante

    for (int i=0; i < tamanho; i++) { // O(N)
        if (v[i] == X) return true; // O(1) apenas uma comparacao
    }

    return false; // O(1)
}
// Removendo as constantes, sobra O(N).
// O unico termo e o de maior grau seria o proprio O(N) = linear
bool exemplo2(vector<int> v, int X) {
    int tamanho = v.size();

    for (int i=0; i < tamanho; i++) { // O(n)
        for (int j=0; j < tamanho; j++) { // O(n)
            if (1 != j && v[i] == v[j])
                return true; // Obs.: Se o tamanho do vetor for o numero 4, serao necessaria 16 operacoes para executar essa funcao. porque seria 4^2
        }   
    }

    return false;
}
// Como tem loop dentro de loop entao multiplicamos = O(n) * O(n) = O(n^2) = linear

bool exemplo3(vector<int> v, int X) {
    int tamanho = v.size();

    for (int i=0; i < tamanho; i++) { // O(n)
        for (int j=0; j < tamanho; j++) { // O(n)
            if (1 != j && v[i] == v[j])
                return true;
        }   
    }

    int ble = 0;
    for (int i=0; i < tamanho; i++) { // O(n)
        if (v[i] == 10) {
            ble = 2*ble;
        }
    }

    int bli = 0;
    for (int i=0; i < tamanho; i++) { // O(n)
        if (v[i] == 10) {
            bli = 2*bli;
        }
    }

    return false;
}
// O(n) * O(n)
// O(n)
// O(n)
// = O(n) * O(n) + O(n) + O(n)
// = O(n^2) + 2*O(n)
// = O(n^2) + 2*O(n) -> Ignorar constante 2
// = O(n^2) + O(n)
// = O(n^2) + O(n) -> qual termo de maior grau?  O(n^2)
// complexidade do codigo do exemplo3 = O(n^2) = Linear
bool exemplo4(vector<int> v, vector<int> w) {
    int tamanho = v.size();
    int tamanho2 = w.size();

    for (int i=0; i < tamanho; i++) { // O(n)
        for (int j=0; j < tamanho2; j++) { // O(x) OBS.: N sao diferentes, tamanho e tamanho2
            if (1 != j && v[i] == v[j])
                return true;
        }   
    }

    return false;
}
// exemplo4 = O(n) * O(x) -> Termo de maior grau -> O(n) * O(x) (como nao tem + entao so tem um termo aqui)
bool exemplo6(vector<int> idades) {
    sort(idades.begin(), idades.end());
    return idades[0] == idades[1];
}
// Olhando na doc a funcao sort = O(NlogN) = muito tempo para executar.
bool exemplo7(set<int> s, vector<int> v) {
    int tamanho = v.size();
    for (int i=0; i < tamanho; i++) { // O (N)
        if (s.count(v[i])) return true; // O(LogN)
    }
}
// O(N) * O(logN) = O(NLogN)