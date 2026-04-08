"""CSV 文件上传与管理接口"""
import os
import pandas as pd
from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse
from loguru import logger

from models.schemas import MessageResponse

router = APIRouter(prefix="/api/csv", tags=["csv"])


@router.post("/upload")
async def upload_csv(
    file: UploadFile = File(...),
    name: Optional[str] = Form(None)
):
    """
    上传 CSV 文件

    Args:
        file: CSV 文件
        name: 可选的自定义名称，默认使用文件名

    Returns:
        上传结果信息
    """
    try:
        logger.info(f"📊 收到 CSV 上传请求: filename={file.filename}, name={name}")

        # 验证文件类型（不区分大小写）
        if not file.filename or not file.filename.lower().endswith('.csv'):
            logger.warning(f"❌ 文件类型验证失败: {file.filename}")
            raise HTTPException(
                status_code=400,
                detail="只支持 CSV 格式文件"
            )

        # 读取文件内容
        content = await file.read()

        # 使用 pandas 解析 CSV
        try:
            from io import StringIO
            df = pd.read_csv(StringIO(content.decode('utf-8')))
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"CSV 文件解析失败: {str(e)}"
            )

        # 确定数据名称
        csv_name = name or file.filename.replace('.csv', '')

        # 存储数据
        from tools.csv_analyzer import upload_csv_data
        success = upload_csv_data(csv_name, df)

        if not success:
            raise HTTPException(
                status_code=500,
                detail="数据存储失败"
            )

        logger.info(f"✅ CSV 文件上传成功: {csv_name}, 形状: {df.shape}")

        return {
            "success": True,
            "message": "CSV 文件上传成功",
            "data": {
                "name": csv_name,
                "rows": len(df),
                "columns": len(df.columns),
                "column_names": list(df.columns)
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"CSV 文件上传失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list")
async def list_csv_files():
    """
    获取所有已上传的 CSV 文件列表

    Returns:
        CSV 文件列表
    """
    try:
        from tools.csv_analyzer import get_available_csvs
        csv_list = get_available_csvs()

        return {
            "success": True,
            "data": csv_list,
            "count": len(csv_list)
        }

    except Exception as e:
        logger.error(f"获取 CSV 列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/delete/{csv_name}")
async def delete_csv_file(csv_name: str):
    """
    删除指定的 CSV 数据

    Args:
        csv_name: 要删除的数据名称

    Returns:
        删除结果
    """
    try:
        from tools.csv_analyzer import clear_csv_data
        success = clear_csv_data(csv_name)

        if not success:
            raise HTTPException(
                status_code=404,
                detail=f"未找到名为 '{csv_name}' 的数据"
            )

        logger.info(f"✅ CSV 数据已删除: {csv_name}")

        return {
            "success": True,
            "message": f"已删除数据: {csv_name}"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"删除 CSV 数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/clear")
async def clear_all_csv():
    """
    清除所有 CSV 数据

    Returns:
        清除结果
    """
    try:
        from tools.csv_analyzer import clear_csv_data
        success = clear_csv_data()

        logger.info("✅ 所有 CSV 数据已清除")

        return {
            "success": True,
            "message": "已清除所有数据"
        }

    except Exception as e:
        logger.error(f"清除 CSV 数据失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/query")
async def query_csv(query: str, csv_name: str = "default"):
    """
    直接执行 CSV 查询（非 Agent 模式）

    Args:
        query: 自然语言查询
        csv_name: CSV 数据名称

    Returns:
        查询结果
    """
    try:
        from tools.csv_analyzer import CSVAnalyzerTool

        tool = CSVAnalyzerTool()
        result = tool._analyze_csv(query, csv_name)

        return MessageResponse(
            content=result,
            role="assistant",
            timestamp=datetime.now().isoformat(),
            references=[]
        )

    except Exception as e:
        logger.error(f"CSV 查询失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/preview/{csv_name}")
async def preview_csv(csv_name: str, rows: int = 5):
    """
    预览 CSV 数据

    Args:
        csv_name: CSV 数据名称
        rows: 预览行数

    Returns:
        数据预览
    """
    try:
        from tools.csv_analyzer import _csv_data_store

        if csv_name not in _csv_data_store:
            raise HTTPException(
                status_code=404,
                detail=f"未找到名为 '{csv_name}' 的数据"
            )

        df = _csv_data_store[csv_name]

        return {
            "success": True,
            "data": {
                "name": csv_name,
                "total_rows": len(df),
                "total_columns": len(df.columns),
                "columns": list(df.columns),
                "preview": df.head(rows).to_dict(orient='records')
            }
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"CSV 预览失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))
