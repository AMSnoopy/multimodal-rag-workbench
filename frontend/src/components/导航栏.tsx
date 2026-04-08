import { useState } from "react";
import { Button } from "./ui/button";
import { Sparkles, Moon, Sun } from "lucide-react";
import { useTheme } from "./theme-provider";

// ✅ 修正点：确保路径是 ../assets/ (两个点，返回上一级)
import logoImage from "../assets/logo.png";
import myQrCode from "../assets/qrcode.png"; 

interface 导航栏Props {}

export function 导航栏({}: 导航栏Props) {
  const { theme, setTheme } = useTheme();
  
  // ✅ 新增状态：控制二维码弹窗显示 (默认为 false 不显示)
  const [showQrCode, setShowQrCode] = useState(false);

  return (
    <>
      {/* --- 顶部导航栏 --- */}
      <nav className="h-16 bg-background/95 backdrop-blur-lg border-b border-border flex items-center justify-between px-6 relative z-50">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-gray-700 to-gray-800 dark:from-gray-200 dark:to-gray-300 rounded-lg flex items-center justify-center shadow-lg overflow-hidden">
            <img src={logoImage} alt="Logo" className="w-full h-full object-cover rounded-lg" />
          </div>
          <div>
            <h1 className="text-lg font-medium text-foreground">
              AmSnoopy
            </h1>
          </div>
        </div>

        <div className="flex items-center gap-4">
          <Button
            variant="outline"
            size="icon"
            onClick={() => setTheme(theme === "light" ? "dark" : "light")}
            className="w-9 h-9"
          >
            <Sun className="h-4 w-4 rotate-0 scale-100 transition-all dark:-rotate-90 dark:scale-0" />
            <Moon className="absolute h-4 w-4 rotate-90 scale-0 transition-all dark:rotate-0 dark:scale-100" />
          </Button>
          
          {/* ✅ 修改后的按钮：点击触发 setShowQrCode(true) */}
          <Button 
            onClick={() => setShowQrCode(true)}
            className="shadow-lg hover:shadow-xl transition-all duration-300 relative overflow-hidden group"
          >
            <span className="absolute inset-0 bg-gradient-to-r from-white/0 via-white/10 to-white/0 -skew-x-12 transform -translate-x-full group-hover:translate-x-full transition-transform duration-700"></span>
            <Sparkles className="w-4 h-4 mr-2" />
            获取作者联系方式
          </Button>
        </div>
      </nav>

      {/* --- ✅ 新增：二维码弹窗 (Modal) --- */}
      {showQrCode && (
        <div 
          className="fixed inset-0 z-[100] bg-black/60 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in duration-200"
          onClick={() => setShowQrCode(false)} // 点击遮罩层关闭
        >
          <div 
            className="bg-background border border-border p-6 rounded-2xl shadow-2xl relative max-w-sm w-full flex flex-col items-center animate-in zoom-in-95 duration-200"
            onClick={(e) => e.stopPropagation()} // 阻止冒泡，防止点击卡片内容时关闭
          >
            {/* 标题 */}
            <h3 className="text-xl font-bold mb-4 text-foreground">
              扫码联系我
            </h3>

            {/* 二维码图片容器 */}
            <div className="w-48 h-48 bg-gray-100 rounded-xl overflow-hidden mb-4 border border-border">
              <img 
                src={myQrCode} 
                alt="作者二维码" 
                className="w-full h-full object-cover" 
              />
            </div>

            <p className="text-sm text-muted-foreground text-center">
              请备注来源，谢谢！
            </p>

            {/* 关闭按钮 */}
            <Button 
              variant="ghost" 
              size="sm" 
              onClick={() => setShowQrCode(false)}
              className="mt-4 w-full"
            >
              关闭
            </Button>
          </div>
        </div>
      )}
    </>
  );
}