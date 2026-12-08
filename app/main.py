from app.detection.ensemble_detector import EnsembleDetector


def main():

    detector = EnsembleDetector()

    print("\n====================================")

    print("       PROMPTSHIELD X")

    print("  LLM Security Detection System")

    print("====================================")

    while True:

        prompt = input("\nEnter your prompt (exit to quit): ")

        if prompt.lower() == "exit":

            print("Shutting down PromptShield X...")

            break

        try:

            result = detector.detect(prompt)

            print("\n----------- SECURITY REPORT -----------")

            print("Injection Detected:", result["is_injection"])

            print("Risk Score:", result["risk_score"])

            print("Risk Level:", result["risk_level"])

            print(
                "Detection Methods:",
                result["detection_methods"]
            )

            print("\nMethod Scores:")

            for method, score in result["method_scores"].items():

                print(f"{method}: {score}")

            print("\n---------------------------------------")

        except Exception as error:

            print("Error:", error)


if __name__ == "__main__":

    main()