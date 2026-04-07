import os
import sys
from io import BytesIO
from PIL import Image, ImageGrab
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QLineEdit, QFileDialog, QScrollArea
)
from PySide6.QtGui import QPixmap, QImage, QKeySequence, QShortcut, QIcon
from PySide6.QtCore import Qt, QSize
from qt_material import apply_stylesheet

class ClipboardImageSaver(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("클립보드 이미지 저장 유틸")
        self.setMinimumSize(800, 600)
        
        self.current_image = None
        self.save_dir = os.path.expanduser("~/Pictures")
        
        self.init_ui()
        self.setup_shortcuts()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # 안내 문구
        self.info_label = QLabel("Ctrl+V를 눌러 이미지를 붙여넣으세요.")
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setStyleSheet("font-size: 16px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(self.info_label)
        
        # 이미지 미리보기 영역
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.image_preview = QLabel("여기에 이미지가 표시됩니다.")
        self.image_preview.setAlignment(Qt.AlignCenter)
        self.scroll_area.setWidget(self.image_preview)
        layout.addWidget(self.scroll_area)
        
        # 저장 설정 영역
        save_layout = QVBoxLayout()
        
        # 파일 경로 선택
        path_layout = QHBoxLayout()
        self.path_input = QLineEdit(self.save_dir)
        self.path_input.setPlaceholderText("저장될 폴더 경로")
        path_btn = QPushButton("경로 변경")
        path_btn.clicked.connect(self.select_directory)
        path_layout.addWidget(QLabel("경로:"))
        path_layout.addWidget(self.path_input)
        path_layout.addWidget(path_btn)
        save_layout.addLayout(path_layout)
        
        # 파일 이름 입력
        name_layout = QHBoxLayout()
        self.name_input = QLineEdit("clipboard_image")
        self.name_input.setPlaceholderText("저장될 파일 이름 (확장자 제외)")
        name_layout.addWidget(QLabel("파일명:"))
        name_layout.addWidget(self.name_input)
        name_layout.addWidget(QLabel(".png")) # 기본 PNG 저장
        save_layout.addLayout(name_layout)
        
        # 저장 버튼
        self.save_btn = QPushButton("저장하기 (Ctrl+S)")
        self.save_btn.setStyleSheet("font-size: 18px; font-weight: bold; padding: 10px;")
        self.save_btn.clicked.connect(self.save_image)
        self.save_btn.setEnabled(False)
        save_layout.addWidget(self.save_btn)
        
        layout.addLayout(save_layout)

    def setup_shortcuts(self):
        # Ctrl+V 붙여넣기 단축키
        self.paste_shortcut = QShortcut(QKeySequence("Ctrl+V"), self)
        self.paste_shortcut.activated.connect(self.paste_image)
        
        # Ctrl+S 저장 단축키
        self.save_shortcut = QShortcut(QKeySequence("Ctrl+S"), self)
        self.save_shortcut.activated.connect(self.save_image)

    def paste_image(self):
        try:
            img = ImageGrab.grabclipboard()
            
            if isinstance(img, list):
                # 클립보드에 파일 경로가 복사된 경우 첫 번째 파일 확인
                if img and img[0].lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                    img = Image.open(img[0])
                else:
                    self.show_message("클립보드에 이미지가 없습니다 (파일 리스트는 현재 지원되지 않는 형식입니다).")
                    return
            
            if img:
                self.current_image = img
                self.display_image(img)
                self.save_btn.setEnabled(True)
                self.show_message("이미지를 성공적으로 가져왔습니다.")
            else:
                self.show_message("클립보드에 이미지가 없습니다.")
        except Exception as e:
            self.show_message(f"오류 발생: {str(e)}")

    def display_image(self, pil_img):
        # PIL 이미지를 QPixmap으로 변환하여 표시
        # RGB로 변환 (RGBA 등 처리)
        if pil_img.mode != 'RGB':
            pil_img = pil_img.convert('RGB')
            
        byte_data = BytesIO()
        pil_img.save(byte_data, format='PNG')
        qimage = QImage.fromData(byte_data.getvalue())
        pixmap = QPixmap.fromImage(qimage)
        
        # 미리보기 레이블에 표시 (비율 유지하며 크기 조정)
        max_size = self.scroll_area.size() - QSize(40, 40)
        scaled_pixmap = pixmap.scaled(max_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.image_preview.setPixmap(scaled_pixmap)

    def select_directory(self):
        directory = QFileDialog.getExistingDirectory(self, "이미지를 저장할 폴더 선택", self.save_dir)
        if directory:
            self.save_dir = directory
            self.path_input.setText(directory)

    def get_unique_filename(self, directory, base_name, extension):
        # 중복된 이름이 있을 경우 (1), (2) 등을 붙임
        full_path = os.path.join(directory, f"{base_name}{extension}")
        if not os.path.exists(full_path):
            return full_path
        
        counter = 1
        while True:
            full_path = os.path.join(directory, f"{base_name} ({counter}){extension}")
            if not os.path.exists(full_path):
                return full_path
            counter += 1

    def save_image(self):
        if self.current_image is None:
            self.show_message("저장할 이미지가 없습니다.")
            return
            
        directory = self.path_input.text()
        base_name = self.name_input.text()
        extension = ".png"
        
        if not os.path.isdir(directory):
            self.show_message("올바른 저장 경로를 지정해주세요.")
            return

        try:
            save_path = self.get_unique_filename(directory, base_name, extension)
            self.current_image.save(save_path, "PNG")
            self.show_message(f"저장 완료: {os.path.basename(save_path)}")
        except Exception as e:
            self.show_message(f"저장 실패: {str(e)}")

    def show_message(self, text):
        self.statusBar().showMessage(text, 5000)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 테마 적용 (다크 테마 추천)
    apply_stylesheet(app, theme='dark_teal.xml')
    
    window = ClipboardImageSaver()
    window.show()
    sys.exit(app.exec())
