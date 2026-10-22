# Navegação Touchless

Aplicação de navegação sem contato que usa uma câmera para reconhecer a mão e transformar alguns gestos em comandos do mouse. A proposta é permitir interações básicas com a tela sem tocar no mouse ou no teclado.

![Demonstração da aplicação Navegação Touchless](image.png)

## Como funciona

O programa lê imagens de uma câmera e processa cada quadro (frame) em uma sequência de etapas:

1. **Captura do vídeo:** o OpenCV abre o endereço de vídeo configurado em `main.py`.
2. **Preparação da imagem:** o quadro é espelhado horizontalmente e convertido para o formato de cor esperado pelo MediaPipe.
3. **Detecção da mão:** o MediaPipe identifica até duas mãos e estima os pontos de referência (landmarks) de cada uma.
4. **Reconhecimento e confirmação:** o reconhecedor de gestos analisa a imagem. A aplicação usa uma verificação de estabilidade configurada para cinco resultados consecutivos antes de considerar uma mudança de gesto.
5. **Execução do comando:** as coordenadas e a posição dos dedos são avaliadas para decidir se há um comando. A biblioteca PyAutoGUI controla o cursor, os cliques e a rolagem.
6. **Visualização:** a janela do vídeo mostra os pontos e as conexões da mão, além do gesto ou estado detectado.

O detector e o reconhecedor trabalham em modo de transmissão ao vivo (LIVE_STREAM). Os resultados são atualizados por callbacks enquanto os quadros são enviados para processamento.

## Gestos e comandos

| Gesto | Comportamento |
| --- | --- |
| Mão aberta | Exibe o estado “Aguardando comandos”; não executa uma ação no mouse. |
| Pinça entre polegar e indicador | Clique esquerdo. |
| Mão fechada | Clique direito. |
| Indicador apontando para cima | Rola a página para cima. |
| Indicador apontando para baixo | Rola a página para baixo. |
| Indicador apontando em outra direção | Move o cursor. |

Os gestos são avaliados pelas posições relativas dos landmarks. Por exemplo, a pinça é identificada pela distância entre as pontas do polegar e do indicador; o apontar considera a direção do indicador e se os outros dedos estão dobrados.

Há um intervalo mínimo de **0,5 segundo** entre execuções de comandos para reduzir repetições rápidas. O movimento do cursor usa uma margem nas bordas da imagem e uma suavização para tornar o deslocamento menos brusco.

## Organização do projeto

O código separa responsabilidades em componentes:

- `main.py`: coordena a captura de vídeo e conecta os serviços.
- `interface/`: define contratos para detector, reconhecedor, renderizador e executor de comandos.
- `service/HandDetector.py`: detecta as mãos e converte seus pontos em dados da aplicação.
- `service/GestureClassifier.py`: reconhece gestos com o MediaPipe e acompanha a estabilidade do resultado.
- `service/GestureCommands.py`: interpreta os landmarks e executa ações do mouse.
- `service/HandRenderer.py`: desenha landmarks, conexões e informações sobre o gesto.
- `domain/models.py`: define os modelos de dados e regras geométricas dos gestos.
- `service/hand_landmarker.task` e `service/gesture_recognizer.task`: arquivos de modelo necessários para a detecção e o reconhecimento.

Essa divisão facilita entender e manter o fluxo: cada serviço tem uma função específica e as interfaces permitem trocar ou testar componentes com menos dependências entre eles.

## Requisitos

- Python instalado.
- Câmera acessível como stream de vídeo, ou uma webcam local configurada no código.
- Dependências listadas em `requirements.txt`.
- Os dois arquivos de modelo `.task` presentes na pasta `service/`.

## Instalação e execução

No PowerShell, a partir da pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

Para encerrar a aplicação, pressione **Esc** na janela do vídeo.

## Configuração da câmera

Em `main.py`, a variável `ip_url` contém atualmente o endereço do stream de vídeo usado pela aplicação. Altere-o para o endereço acessível da sua câmera IP.

Para usar uma webcam conectada diretamente ao computador, substitua a abertura do stream por um índice de câmera, por exemplo:

```python
cap = cv2.VideoCapture(0)
```

Se a câmera não abrir, verifique o endereço ou índice, a conexão de rede e se outro programa já está usando o dispositivo.

## Vantagens

- **Interação sem contato:** permite acionar comandos básicos sem tocar nos periféricos.
- **Uso de equipamento comum:** a entrada é uma câmera; não é necessário um controle físico especializado.
- **Retorno visual:** os landmarks e o estado do gesto aparecem sobre o vídeo, ajudando a acompanhar o reconhecimento.
- **Componentes separados:** detecção, reconhecimento, renderização e comandos têm responsabilidades distintas, facilitando futuras adaptações.
- **Ações essenciais de navegação:** o protótipo contempla posicionamento do cursor, cliques e rolagem.

Essas vantagens dependem de boa iluminação, enquadramento e qualidade do vídeo. O sistema é um protótipo e não substitui interfaces assistivas certificadas ou dispositivos de entrada convencionais.

## Observações e limitações

- A confirmação do gesto compara resultados consecutivos e está configurada para cinco quadros. Como os resultados incluem coordenadas dos landmarks, pequenas variações da mão podem influenciar essa confirmação.
- No código atual, o ponto usado para mover o cursor é o primeiro landmark retornado pelo modelo (a região do pulso), embora o método de movimentação aceite uma coordenada chamada de ponta do indicador.
- A aplicação depende de câmera ativa, modelos disponíveis e permissões do sistema para que PyAutoGUI controle o mouse.
- A URL do stream está definida diretamente em `main.py`; é necessário ajustá-la para cada ambiente que utilize uma câmera IP.
