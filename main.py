import cv2

from interface import IGestureClassifier, IGestureCommands, IHandRenderer, IHandDetector
from service import GestureClassifier, GestureCommands, HandRenderer, HandDetector

class NavegacaoApp:
    
    def __init__(
        self,
        detector: IHandDetector.BaseDetector,
        renderer: IHandRenderer.BaseRenderer,
        classifier: IGestureClassifier.BaseClassifier,
        executor: IGestureCommands.BaseCommands,
    ) -> None:
        self.detector = detector
        self.renderer = renderer
        self.classifier = classifier
        self.executor = executor
         
    def run(self) -> None:
        """Inicialização de webcam e leitura de gestos para navegação"""

        ip_url = "http://10.15.3.243:8080/video"
        cap = cv2.VideoCapture(ip_url)

        if not cap.isOpened():
            print("Não foi possível abrir a webcam")
            exit()

        try:
            while cap.isOpened():
                success, frame = cap.read()
                if not success or frame is None:
                    print("Algum problema")
                    break 
                
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # detecção de mão
                self.detector.process_frame(rgb_frame)
                result = self.detector.get_latest_result()
                
                #detecção de gesto
                if result.hands_count > 0:
                    detect_gesture = self.classifier.classify(rgb_frame)
                    result_gesture = self.classifier.get_latest_result()
                    if result_gesture.hands_count > 0:
                        self.executor.execute(result_gesture.hands[0])
                    else:
                        self.detect_gesture = None
                
                # renderização
                annotated_frame = self.renderer.render_landmarks_on_image(frame, result)
                

                cv2.imshow("Navegação por gestos.", cv2.cvtColor(annotated_frame, cv2.COLOR_RGB2BGR))
                
                key = cv2.waitKey(1) & 0xFF
                if key == 27: # ESC
                    break
        finally:
            cap.release()
            cv2.destroyAllWindows()
            
if __name__ == "__main__":
    detector_service = HandDetector.HandDetector()
    renderer_service = HandRenderer.HandRenderer()
    classifier_service = GestureClassifier.GestureClassifier()
    executor_service = GestureCommands.GestureCommands()
    
    app = NavegacaoApp(
        detector=detector_service,
        renderer=renderer_service,
        classifier=classifier_service,
        executor=executor_service,
    )
    try:
        app.run()
    finally:
        detector_service.close()
        classifier_service.close()
        executor_service.limpar()