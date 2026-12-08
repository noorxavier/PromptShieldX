
from app.detection.ensemble_detector import EnsembleDetector


def main():

    detector = EnsembleDetector()

    print("\n======================================")
    print("           PROMPTSHIELD X")
    print("     ML-POWERED SECURITY ENGINE")
    print("======================================")

    while True:

        prompt = input("\nEnter prompt (exit to quit): ")

        if prompt.lower() == "exit":
            break

        try:

            result = detector.detect(prompt)

            print("\n========== SECURITY REPORT ==========")

            print(
                "Injection:",
                result["is_injection"]
            )

            print(
                "Risk Score:",
                result["risk_score"]
            )

            print(
                "Risk Level:",
                result["risk_level"]
            )

            print("\nDetection Scores:")

            for method, score in result["method_scores"].items():

                print(f"{method}: {score}")

            print("\nDetection Methods:")

            for method in result["detection_methods"]:

                print("-", method)

            print("\nML Probabilities:")

            ml = result["details"]["machine_learning"]

            print(
                "Malicious:",
                ml["malicious_probability"]
            )

            print(
                "Benign:",
                ml["benign_probability"]
            )

            print("======================================")

        except Exception as error:

            print("Detection Error:", error)


if __name__ == "__main__":

    main()
