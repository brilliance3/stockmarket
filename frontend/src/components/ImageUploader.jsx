import { useCallback } from "react";
import { useDropzone } from "react-dropzone";

export default function ImageUploader({ onFileSelect }) {
  const onDrop = useCallback(
    (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        onFileSelect(acceptedFiles[0]);
      }
    },
    [onFileSelect]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      "image/png": [".png"],
      "image/jpeg": [".jpg", ".jpeg"],
      "image/webp": [".webp"],
    },
    maxSize: 10 * 1024 * 1024,
    multiple: false,
  });

  return (
    <div {...getRootProps()} className={`uploader ${isDragActive ? "drag" : ""}`}>
      <input {...getInputProps()} />
      <p>차트 이미지를 드래그하거나 클릭해 업로드하세요 (PNG/JPG/WEBP, 최대 10MB)</p>
    </div>
  );
}
