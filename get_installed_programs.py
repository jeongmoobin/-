import winreg
import csv
import os
from datetime import datetime

def get_installed_programs():
    programs = []
    # Registry paths where installed programs are listed
    paths = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall")
    ]

    for hkey, path in paths:
        try:
            key = winreg.OpenKey(hkey, path)
            for i in range(0, winreg.QueryInfoKey(key)[0]):
                try:
                    subkey_name = winreg.EnumKey(key, i)
                    subkey = winreg.OpenKey(key, subkey_name)
                    
                    try:
                        name = str(winreg.QueryValueEx(subkey, "DisplayName")[0]).strip()
                        if not name:
                            continue
                            
                        try:
                            version = str(winreg.QueryValueEx(subkey, "DisplayVersion")[0]).strip()
                        except OSError:
                            version = "Unknown"
                        try:
                            publisher = str(winreg.QueryValueEx(subkey, "Publisher")[0]).strip()
                        except OSError:
                            publisher = "Unknown"
                        try:
                            install_date = str(winreg.QueryValueEx(subkey, "InstallDate")[0]).strip()
                        except OSError:
                            install_date = "Unknown"

                        # 중복 방지
                        if name not in [p['Name'] for p in programs]:
                            programs.append({
                                'Name': name,
                                'Version': version,
                                'Publisher': publisher,
                                'InstallDate': install_date
                            })
                    except OSError:
                        pass
                except OSError:
                    continue
        except OSError:
            continue
            
    # 이름순으로 정렬
    programs.sort(key=lambda x: str(x['Name']).lower())
    return programs

def main():
    print("설치된 프로그램 목록을 수집하는 중입니다...")
    programs = get_installed_programs()
    
    print(f"총 {len(programs)}개의 프로그램이 발견되었습니다.")
    
    # 결과를 화면에 일부 출력 (최대 10개)
    print("-" * 50)
    for p in programs[:10]:
        print(f"이름: {p['Name']} / 버전: {p['Version']} / 제작사: {p['Publisher']}")
    if len(programs) > 10:
        print(f"... 외 {len(programs) - 10}개 프로그램")
    print("-" * 50)
    
    # CSV 파일로 저장 (사용자 규칙에 따라 CSV는 cp949 인코딩 사용)
    filename = f"installed_programs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    try:
        with open(filename, 'w', newline='', encoding='cp949', errors='ignore') as f:
            writer = csv.DictWriter(f, fieldnames=['Name', 'Version', 'Publisher', 'InstallDate'])
            writer.writeheader()
            writer.writerows(programs)
        print(f"프로그램 목록이 현재 폴더의 '{filename}'에 저장되었습니다.")
    except Exception as e:
        print(f"파일 저장 중 오류가 발생했습니다: {e}")

if __name__ == "__main__":
    main()
