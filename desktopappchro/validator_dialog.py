import sys
import threading
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel, QMessageBox
from PyQt5.QtCore import pyqtSignal, Qt
import os
import subprocess

import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

class ValidatorDialog(QDialog):
    validation_complete = pyqtSignal(object, object)  # results, report_path
    append_text_signal = pyqtSignal(str)
    report_saved_signal = pyqtSignal(str)
    proceed_signal = pyqtSignal()

    def __init__(self, folder_path, model_path, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Validation Process")
        self.setMinimumSize(800, 550)
        self.folder_path = folder_path
        self.model_path = model_path
        self._input_event = threading.Event()
        self._input_value = None
        self._output_buffer = []
        self._waiting_for_input = False
        self._validator_thread = None
        self._results = None
        self._report_path = None

        layout = QVBoxLayout(self)
        self.text_area = QTextEdit(self)
        self.text_area.setReadOnly(True)
        self.input_label = QLabel("Input:")
        self.input_line = QLineEdit(self)
        self.input_line.returnPressed.connect(self.handle_input)
        self.input_label.hide()
        self.input_line.hide()
        layout.addWidget(self.text_area)
        layout.addWidget(self.input_label)
        layout.addWidget(self.input_line)
        self.close_button = QPushButton("Close", self)
        self.close_button.clicked.connect(self.accept)
        self.close_button.setEnabled(False)
        layout.addWidget(self.close_button)

        self.append_text_signal.connect(self.append_text)
        self.report_saved_signal.connect(self.show_report_saved_message)
        self.proceed_signal.connect(self.show_proceed_dialog)
        self.start_validation()

    def append_text(self, text):
        # Filter out technical/system lines and internal corrections
        technical_patterns = [
            'Processed:', '→', '\\', '/', 'ready_to_display', 'classified_ready_to_make_transparent', 'C:',
            'Autosome folders with incorrect image count',
            'No misplaced autosomes detected',
            'No misclassified images to correct',
            'All autosome folders have',
            'Deleting prioritized outlier image',
            'Model prediction for',
            'Predicting label for image:',
            'Deleted ',
            'skeleton length',
        ]
        if any(pat in text for pat in technical_patterns):
            return  # Do not display technical/internal correction lines
        self.text_area.append(text)

    def handle_input(self):
        value = self.input_line.text()
        self._input_value = value
        self.input_line.clear()
        self._input_event.set()
        self.input_label.hide()
        self.input_line.hide()
        self._waiting_for_input = False

    def custom_print(self, *args, **kwargs):
        text = ' '.join(str(a) for a in args)
        # Only show lines that are relevant for the doctor
        important_keywords = [
            "Validation complete", "Warning", "Error", "Missing", "Anomaly",
            "Sex chromosome", "group anomaly", "healthy", "proceed", "correct", "detected",
            "Please review", "No misclassified images", "Generating reports", "All autosome folders have", "Detected healthy", "Detected anomalies", "Proceeding to autosome validation"
        ]
        # Show only if matches important keywords
        if any(kw.lower() in text.lower() for kw in important_keywords):
            self.append_text_signal.emit(text)
        # Always collect all output in buffer for possible future use
        self._output_buffer.append(text)

    def custom_input(self, prompt=""):
        # Detect if this is a move prompt with a file path
        if prompt.strip().startswith("Move ") and ("ready_to_make_transparent" in prompt or "\\" in prompt or "/" in prompt):
            # Try to extract chromosome and folder info
            import re
            match = re.search(r"Move .*[\\/](\d+)[\\/](\d+[a-zA-Z]*)\.png to folder (\d+).*", prompt)
            if match:
                chrom_from = match.group(2)
                folder_to = match.group(3)
                user_prompt = (
                    f"\n⚠️ We detected a possible error in the chromosome classification.\n"
                    f"Chromosome {chrom_from} appears to be in the wrong folder.\n"
                    f"Our AI feature extraction suggests it should be in folder {folder_to} instead.\n"
                    f"\nFor best results, we highly recommend fixing this.\n"
                    f"Type 'yes' to move Chromosome {chrom_from} to folder {folder_to}, or 'no' to skip."
                )
            else:
                user_prompt = (
                    "\n⚠️ We detected a possible error in the chromosome classification.\n"
                    "A chromosome appears to be in the wrong folder. Our AI suggests moving it to the correct folder.\n"
                    "Type 'yes' to fix, or 'no' to skip."
                )
            self.append_text(user_prompt)
            self.input_label.setText("Your decision:")
        else:
            self.append_text(prompt)
            self.input_label.setText(prompt)
        self.input_label.show()
        self.input_line.show()
        self.input_line.setFocus()
        self._waiting_for_input = True
        self._input_event.clear()
        self._input_event.wait()  # Wait for user input
        return self._input_value

    def start_validation(self):
        self._validator_thread = threading.Thread(target=self.run_validator, daemon=True)
        self._validator_thread.start()

    def run_validator(self):
        # Dynamically import ChromosomeValidator
        sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'featureextract')))
        from chromosome_validator import ChromosomeValidator
        import builtins
        # Patch print and input
        orig_print = builtins.print
        orig_input = builtins.input
        builtins.print = self.custom_print
        builtins.input = self.custom_input
        try:
            validator = ChromosomeValidator(self.folder_path, self.model_path)
            results, report_path = validator.run_validation()
            self._results = results
            self._report_path = report_path
            self.append_text("\n✅ Validation complete!")
        except Exception as e:
            self.append_text(f"\n❌ Error: {e}")
        finally:
            builtins.print = orig_print
            builtins.input = orig_input
            self.close_button.setEnabled(True)
            self.append_text("\nEverything is done. Press Yes to proceed.")
            self.proceed_signal.emit()

    def show_proceed_dialog(self):
        reply = QMessageBox.question(
            self,
            "Proceed",
            "Everything is done. Press Yes to proceed.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.Yes
        )
        if reply == QMessageBox.Yes:
            self.run_make_transparent()
        else:
            self.append_text("You chose not to proceed.")
            self.validation_complete.emit(self._results, self._report_path)

    def run_make_transparent(self):
        # Adjust the path to your make_transparent.py as needed
        script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "make_transparent.py"))
        try:
            result = subprocess.run([sys.executable, script_path], capture_output=True, text=True)
            if result.returncode == 0:
                # Do not show the message here; it will be shown after Process Images Again
                pass
            else:
                self.append_text("❌ There was an error updating transparent images. Please contact support.")
        except Exception as e:
            self.append_text(f"❌ Error running make_transparent: {e}")
        # Show report saved message in the main thread
        if self._report_path:
            self.report_saved_signal.emit(self._report_path)
        # Now emit the signal to continue the workflow
        self.validation_complete.emit(self._results, self._report_path)

    def show_report_saved_message(self, report_path):
        QMessageBox.information(self, "Report Saved", f"A report was saved. Check:\n{report_path}") 