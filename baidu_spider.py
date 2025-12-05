import requests
import sys
from urllib.parse import quote
from bs4 import BeautifulSoup


def baidu_search(query):
    """
    百度搜索爬虫函数
    :param query: 搜索关键词
    :return: 结构化的搜索结果列表
    """
    # 百度搜索URL
    base_url = "https://www.baidu.com/s"
    # 设置详细的请求头，模拟真实浏览器
    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br, zstd',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Host': 'www.baidu.com',
        'Sec-Ch-Ua': '"Not A(Brand";v="99", "Microsoft Edge";v="121", "Chromium";v="121"',
        'Sec-Ch-Ua-Mobile': '?0',
        'Sec-Ch-Ua-Platform': '"Windows"',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-User': '?1',
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36 Edg/121.0.0.0'
    }
    
    try:
        # 构建请求URL
        url = f"{base_url}?wd={quote(query)}"
        # 创建请求头副本，明确告诉服务器不接受压缩格式
        headers_copy = headers.copy()
        headers_copy['Accept-Encoding'] = 'identity'  # 不接受压缩
        
        # 发送GET请求
        response = requests.get(url, headers=headers_copy)
        # 检查响应状态码
        response.raise_for_status()
        
        # 获取原始字节内容
        content = response.content
        
        # 尝试多种编码方式
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
        for encoding in encodings:
            try:
                text = content.decode(encoding)
                # 验证解码是否成功
                if '<!DOCTYPE html>' in text or '百度搜索' in text:
                    # 解析HTML并提取搜索结果
                    return parse_baidu_results(text)
            except UnicodeDecodeError:
                continue
        
        # 如果所有编码都失败，返回None
        return None
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return None


def parse_baidu_results(html):
    """
    解析百度搜索结果
    :param html: 百度搜索结果页面的HTML内容
    :return: 结构化的搜索结果列表
    """
    results = []
    soup = BeautifulSoup(html, 'html.parser')
    
    # 查找搜索结果项
    # 百度搜索结果的主要容器
    result_containers = soup.find_all(['div', 'ol'], class_=['result', 'c-container', 'result-op', 'opr-toplist1-table_content'])    
    
    for container in result_containers:
        # 跳过广告和特殊结果
        if container.get('class') and ('ec_wise_ad' in container.get('class') or 'ad_corp' in container.get('class')):
            continue
            
        item = {
            'title': '',
            'url': '',
            'summary': '',
            'source': '',
            'type': 'normal'  # 普通搜索结果
        }
        
        # 提取标题和链接
        title_elem = container.find('h3', class_=['t', 'ec_title']) or container.find('a', class_=['ec_title'])        
        if title_elem:
            if title_elem.name == 'h3':
                a_tag = title_elem.find('a')
                if a_tag:
                    item['title'] = a_tag.text.strip()
                    item['url'] = a_tag.get('href', '')
            else:
                item['title'] = title_elem.text.strip()
                item['url'] = title_elem.get('href', '')
        
        # 如果没有找到标题，可能是另一种结果格式
        if not item['title']:
            a_tag = container.find('a')
            if a_tag:
                item['title'] = a_tag.text.strip()
                item['url'] = a_tag.get('href', '')
        
        # 提取摘要
        summary_elem = container.find('div', class_=['c-abstract', 'content', 'ec_desc']) or container.find('span', class_='content')
        if summary_elem:
            item['summary'] = summary_elem.text.strip()
        
        # 提取来源
        source_elem = container.find('a', class_='c-showurl') or container.find('span', class_=['c-showurl', 'm'])        
        if source_elem:
            item['source'] = source_elem.text.strip()
        
        # 处理特殊结果类型
        if container.get('class') and 'opr-toplist1-table_content' in container.get('class'):
            item['type'] = 'toplist'
        elif container.get('class') and 'result-op' in container.get('class'):
            item['type'] = 'special'
        
        # 只添加有内容的结果
        if item['title'] and (item['summary'] or item['url']):
            results.append(item)
    
    # 如果没有找到结果，尝试另一种DOM结构
    if not results:
        # 查找所有可能的结果项
        all_items = soup.find_all('div')
        for item in all_items:
            if item.get('id') and item.get('id').startswith('result_'):
                # 提取标题
                title = item.find('h3').text.strip() if item.find('h3') else ''
                # 提取链接
                link = item.find('a').get('href', '') if item.find('a') else ''
                # 提取摘要
                summary = ''
                abstract = item.find('div', class_='c-abstract')
                if abstract:
                    summary = abstract.text.strip()
                
                if title and (summary or link):
                    results.append({
                        'title': title,
                        'url': link,
                        'summary': summary,
                        'source': '',
                        'type': 'normal'
                    })
    
    return results


if __name__ == "__main__":
    # 支持命令行参数
    if len(sys.argv) > 1:
        keyword = " ".join(sys.argv[1:])
    else:
        # 默认搜索关键词"成都"
        keyword = "成都"
        print(f"未提供搜索关键词，使用默认关键词: {keyword}")
    
    result = baidu_search(keyword)
    if result:
        print(f"\n搜索关键词 '{keyword}' 的结果页面内容（前2000字符）:")
        # 处理编码问题
        try:
            print(result[:2000])
        except UnicodeEncodeError:
            # 编码为GBK并忽略无法编码的字符
            print(result[:2000].encode('gbk', errors='ignore').decode('gbk'))
        print(f"\n完整页面长度: {len(result)} 字符")
    else:
        print("搜索失败")
