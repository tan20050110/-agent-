import { useState } from 'react';
import { Upload, message, List, Button, Tag } from 'antd';
import { InboxOutlined, FilePdfOutlined, FileImageOutlined, FileExcelOutlined } from '@ant-design/icons';
import { uploadFile } from '@/api/client';
import type { UploadedFile } from '@/types';

const { Dragger } = Upload;

interface Props {
  files: UploadedFile[];
  onChange: (files: UploadedFile[]) => void;
}

function getIcon(mime: string) {
  if (mime.startsWith('image/')) return <FileImageOutlined />;
  if (mime.includes('pdf')) return <FilePdfOutlined />;
  if (mime.includes('excel') || mime.includes('sheet')) return <FileExcelOutlined />;
  return <InboxOutlined />;
}

export default function FileUpload({ files, onChange }: Props) {
  const [uploading, setUploading] = useState(false);

  const handleUpload = async (file: File) => {
    setUploading(true);
    try {
      const result = await uploadFile(file);
      onChange([...files, result]);
      message.success(`${file.name} 上传成功`);
    } catch {
      message.error(`${file.name} 上传失败`);
    } finally {
      setUploading(false);
    }
    return false;
  };

  return (
    <div>
      <Dragger
        multiple
        showUploadList={false}
        beforeUpload={handleUpload}
        disabled={uploading}
        accept=".pdf,.xlsx,.xls,.jpg,.jpeg,.png,.gif,.webp"
      >
        <p className="ant-upload-drag-icon"><InboxOutlined /></p>
        <p className="ant-upload-text">点击或拖拽文件到此处上传</p>
        <p className="ant-upload-hint">支持 PDF、Excel、图片</p>
      </Dragger>

      {files.length > 0 && (
        <List
          style={{ marginTop: 12 }}
          size="small"
          dataSource={files}
          renderItem={(f) => (
            <List.Item
              actions={[
                <Button
                  type="link"
                  danger
                  size="small"
                  onClick={() => onChange(files.filter((x) => x.stored_name !== f.stored_name))}
                >
                  移除
                </Button>,
              ]}
            >
              {getIcon(f.mime_type)}
              <span style={{ marginLeft: 8 }}>{f.filename}</span>
              <Tag style={{ marginLeft: 8 }}>{(f.size / 1024).toFixed(0)} KB</Tag>
            </List.Item>
          )}
        />
      )}
    </div>
  );
}
