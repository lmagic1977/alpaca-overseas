"""EW3 content from the user-supplied availability list dated 2026-11-17."""
from html import escape
from urllib.parse import quote

def section():
    jobs = [
      ('0190','仓储普工','Raleigh, NC','至少 US$28,579 / 年','2026 年 12 月'),
      ('0191','仓储普工','Tampa, FL','至少 US$31,200 / 年','2026 年 12 月'),
      ('0192','仓储普工','Memphis, TN','US$31,075 / 年','2026 年 12 月'),
      ('0193','清洁技术员','Marietta, GA','薪资待确认','2027 年 1–2 月'),
      ('0207','禽肉加工工','Gainesville, GA','US$18.03 / 小时','2027 年 3 月'),
      ('0208','禽肉加工工','Selbyville, DE','US$16.37 / 小时','2027 年 3 月'),
      ('0209','禽肉加工工','Millsboro, DE','US$16.37 / 小时','2027 年 3 月'),
      ('0210','禽肉加工工','Farmerville, LA','US$10.92 / 小时','2027 年 3 月'),
      ('0211','禽肉加工工','Morganton, NC','US$15.99 / 小时','2027 年 3 月'),
      ('0212','禽肉加工工','Lumber Bridge, NC','US$15.41 / 小时','2027 年 3 月'),
      ('0213','鸡蛋包装工','Gettysburg, PA','US$14.34 / 小时','2027 年 3 月'),
      ('0214','禽肉加工工','Winesburg, OH','US$15.18 / 小时','2027 年 3 月'),
      ('0215','禽肉加工工','Canton, OH','US$17.69 / 小时','2027 年 3 月'),
    ]
    for n,loc in enumerate(['New Jersey','Miami, FL','Orlando, FL','Washington, DC','New York, NY','Columbus, OH','Pittsburgh, PA','Houston, TX','San Antonio, TX'],216):
        jobs.append((f'{n:04d}','客房服务员',loc,'薪资待确认','2027 年 4 月'))
    duties = {'仓储普工':'拣货包装、收发货、盘点，维护工作区域并检查产品质量。','清洁技术员':'清洁地面、窗户和镜面，清洁及补充卫生间用品、清运垃圾并记录检查。','禽肉加工工':'使用刀具切割、修整禽肉并去骨。','鸡蛋包装工':'包装鸡蛋并检查质量。','客房服务员':'清洁客房，检查房内设施、电视、收音机及冷暖设备是否正常。'}
    cards = ''
    for num,title,loc,pay,date in jobs:
        url='/contact?service='+quote('美国 EW3')+'&amp;msg='+quote(f'咨询 EW3 岗位 {num}：{title}，{loc}。请确认岗位开放状态、薪资及申请条件。')
        cards += f'<article class="icard" data-industry="{title}"><span class="code">岗位 {num}</span><h3>{title}</h3><p>{loc}</p><p><strong>{pay}</strong></p><p>{duties[title]}</p><p>原清单预计递交：{date}</p><div class="acts"><a class="btn green" href="{url}">咨询此岗位</a></div></article>'
    options=''.join(f'<option>{t}</option>' for t in duties)
    return f'''<section class="sec alt" id="ew3-jobs" data-country-jobs><div class="wrap">
    <div class="head"><div><span class="kicker">美国 EW3 · 岗位资料</span><h2>22 个岗位，按工作类型查找</h2><p>来源：Job Availability List，更新于 2026 年 11 月 17 日。岗位状态需向顾问确认。</p></div></div>
    <p class="ew3-note">薪资按原清单展示，原资料注明为 PWD 最低工资，实际待遇以核实后的雇主文件为准。预计递交时间沿用原资料，具体递交环节需确认，不代表获批、面签或赴美时间。岗位可能随时满额；清单未列明雇主名称、工时和福利，不据此承诺录用或移民结果。</p>
    <div class="country-jobs-filter" data-industry-controls hidden><label class="f" for="ew3-industry">岗位类型<select id="ew3-industry" data-industry-filter><option value="">全部岗位</option>{options}</select></label><p role="status" data-industry-count>显示 22 个岗位</p></div>
    <div class="icards">{cards}</div></div></section>'''
