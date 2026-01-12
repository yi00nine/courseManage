import pandas as pd
from datetime import datetime
from decimal import Decimal
import logging
import os
import sys
from contextlib import contextmanager  # 导入上下文管理器
from typing import List, Dict, Optional
from sqlalchemy import select

current_script_path = os.path.abspath(__file__)
current_script_dir = os.path.dirname(current_script_path)
project_root = os.path.dirname(current_script_dir)
sys.path.insert(0, project_root)


from app.db.session import get_db
from app.models.student import Student
import app.models as models

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

XLSX_FILE_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 
    "data.xlsx"
)

@contextmanager
def db_session():
    """
    封装 get_db() 为上下文管理器，自动获取/关闭会话
    使用方式：with db_session() as db:
    """
    db = next(get_db())  # 从生成器取出真实 Session
    try:
        yield db  # 把 Session 交给 with 语句
    finally:
        db.close()  # 自动关闭会话


def read_xlsx_student_names() -> list:
    """读取XLSX文件，提取第二列（姓名）并去重"""
    try:
        df = pd.read_excel(
            XLSX_FILE_PATH,
            header=0,  
            sheet_name="Sheet2",
            engine="openpyxl"
        )
        # 去重 + 过滤空值
        student_names = df.iloc[:, 1].dropna().unique().tolist()
        logger.info(f"✅ 从XLSX读取到 {len(student_names)} 个不重复的学生姓名：{student_names}")
        return student_names
    except FileNotFoundError:
        logger.error(f"❌ 未找到XLSX文件：{XLSX_FILE_PATH}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ 读取XLSX失败：{str(e)}")
        sys.exit(1)

def insert_student_data(names: list):
    with db_session() as db:
        try:
            existing_names = db.query(Student.name).filter(Student.name.in_(names)).all()
            existing_names = [name[0] for name in existing_names]
            new_names = [name for name in names if name not in existing_names]

            if not new_names:
                logger.info(f"ℹ️ 所有姓名已存在于数据库，无需插入")
                return
            new_students = [Student(name=name) for name in new_names]
            db.add_all(new_students)
            db.commit()
        except Exception as e:
            db.rollback()  # 失败回滚
            logger.error(f"插入失败（已回滚）：{str(e)}")
            raise

def read_xlsx_record_data() -> list:
    """读取XLSX文件，提取上课记录数据"""
    try:
        df = pd.read_excel(
            XLSX_FILE_PATH,
            header=0,  
            sheet_name="Sheet2",
            engine="openpyxl"
        )
        records = df.to_dict(orient="records")
        logger.info(f"✅ 从XLSX读取到 {len(records)} 条上课记录")
        return records
    except FileNotFoundError:
        logger.error(f"❌ 未找到XLSX文件：{XLSX_FILE_PATH}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ 读取XLSX失败：{str(e)}")
        sys.exit(1)

def parse_date(date_val) ->  Optional[datetime.date]:
    if not date_val:  # 处理空值（None/空字符串）
        return None
    
    date_str = str(date_val).strip()
    if "." in date_str:
        date_str = date_str.split(".")[0]
    date_str = "".join([c for c in date_str if c.isdigit()])
    
    if len(date_str) != 8:
        print(f"⚠️ 日期格式错误：{date_val}，需为8位数字（如20250101）")
        return None
    
    try:
        return datetime.strptime(date_str, "%Y%m%d").date()
    except ValueError as e:
        print(f"❌ 解析日期失败：{date_val}，错误：{e}")
        return None
    
def insert_record_data(records: list):
    with db_session() as db:
        try:
            names = [r["学生名字"] for r in records]
            students_map: Dict[str, int] = {
                name: sid for name, sid in db.execute(
                    select(models.Student.name, models.Student.id)
                    .where(models.Student.name.in_(names))
                ).all()
            }
            orm_list = []
            for r in records:
                sid = students_map[r["学生名字"]]
                class_date = parse_date(r["日期"])
                total = Decimal(str(r["课时费"]))

                orm_list.append(models.ClassRecord(
                    student_id=sid,
                    class_date=class_date,
                    total_amount=total,
                    hours=None,                         # 不拆课时
                    final_price_per_hour=None,          # 不拆单价
                    status=models.record.ClassStatus.completed,
                    deduction_type=models.record.DeductionType.NON_BALANCE,
                ))

            db.add_all(orm_list)
            db.commit()
        except Exception as e:
            db.rollback()  # 失败回滚
            logger.error(f"插入上课记录失败（已回滚）：{str(e)}")
            raise

if __name__ == "__main__":
    logger.info("🚀 开始执行学生数据插入脚本")
    # student_names = read_xlsx_student_names()
    # if student_names:
    #     insert_student_data(student_names)
    #     logger.info(f"✅ 成功插入 {len(student_names)} 条学生数据到数据库")
    # else:
    #     logger.info("ℹ️ XLSX中无有效学生姓名，未执行插入操作")
    record_data = read_xlsx_record_data()
    insert_record_data(record_data)
    print(record_data)
    logger.info("🎉 脚本执行完成")