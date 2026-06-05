import { useRef } from 'react';
import { Button, List, Tag, Space } from 'antd';
import { UploadOutlined, FilePdfOutlined, FileImageOutlined, FileExcelOutlined, InboxOutlined, DeleteOutlined } from '@ant-design/icons';
import { uploadFile } from '@/api/client';
import type { UploadedFile } from '@/types';

interface Props {
  files: UploadedFile[];
  onChange: (files: UploadedFile[]) => void;
}

function getIcon(mime: string) {
  if (mime.startsWith('image/')) return <FileImageOutlined />;
  if (mime.includes('pdf')) return <FilePdfOutlined />;
  if (mime.includes('word') || mime.includes('document')) return <FilePdfOutlined />;
  if (mime.includes('excel') || mime.includes('sheet')) return <FileExcelOutlined />;
  return <InboxOutlined />;
}

export default function FileUpload({ files, onChange }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const result = await uploadFile(file);
      onChange([...files, result]);
    } catch {
      // ignore
    }
    if (inputRef.current) inputRef.current.value = '';
  };

  return (
    <div>
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.docx,.doc,.xlsx,.xls,.txt,.jpg,.jpeg,.png,.gif,.webp"
        onChange={handleFileChange}
        style={{ display: 'none' }}
      />
      <Button icon={<UploadOutlined />} onClick={() => inputRef.current?.click()}>
        选择文件
      </Button>

      {files.length > 0 && (
        <List
          style={{ marginTop: 12 }}
          size="small"
          dataSource={files}
          renderItem={(f) => (
            <List.Item
              actions={[
                <Button
                  key="remove"
                  type="link"
                  danger
                  size="small"
                  icon={<DeleteOutlined />}
                  onClick={() => onChange(files.filter((x) => x.stored_name !== f.stored_name))}
                />,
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
