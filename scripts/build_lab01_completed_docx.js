/**
 * Build Lab 1 completed Word document: original guide + OpenCV results.
 */
const fs = require("fs");
const path = require("path");
const {
  Document,
  Packer,
  Paragraph,
  TextRun,
  HeadingLevel,
  ImageRun,
  AlignmentType,
  BorderStyle,
  Table,
  TableRow,
  TableCell,
  WidthType,
  ShadingType,
} = require("docx");

const ROOT = path.resolve(__dirname, "..");
const RESULTS = path.join(ROOT, "assets", "lab01_results");
const OUT_PROJECT = path.join(ROOT, "documents", "CSST106_Lab_Experiment_01_Images.docx");
const OUT_DOWNLOADS = path.join(
  process.env.USERPROFILE || "",
  "Downloads",
  "CSST106_Lab_Experiment_01_Images (1).docx"
);

function p(text, opts = {}) {
  return new Paragraph({
    spacing: { after: 120 },
    ...opts,
    children: [
      new TextRun({
        text,
        font: "Calibri",
        size: 22,
        ...(opts.run || {}),
      }),
    ],
  });
}

function h(text, level = HeadingLevel.HEADING_1) {
  return new Paragraph({
    heading: level,
    spacing: { before: 240, after: 120 },
    children: [new TextRun({ text, font: "Calibri", bold: true, size: level === HeadingLevel.HEADING_1 ? 28 : 24 })],
  });
}

function labelValue(label, value) {
  return new Paragraph({
    spacing: { after: 60 },
    children: [
      new TextRun({ text: `${label} `, font: "Calibri", bold: true, size: 22 }),
      new TextRun({ text: value, font: "Calibri", size: 22 }),
    ],
  });
}

function imgPara(fileName, caption, width = 420, height = 315) {
  const buf = fs.readFileSync(path.join(RESULTS, fileName));
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 120, after: 60 },
      children: [
        new ImageRun({
          type: "png",
          data: buf,
          transformation: { width, height },
        }),
      ],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [
        new TextRun({ text: caption, font: "Calibri", italics: true, size: 18, color: "555555" }),
      ],
    }),
  ];
}

const metaBorder = {
  top: { style: BorderStyle.SINGLE, size: 4, color: "CCCCCC" },
  bottom: { style: BorderStyle.SINGLE, size: 4, color: "CCCCCC" },
  left: { style: BorderStyle.SINGLE, size: 4, color: "CCCCCC" },
  right: { style: BorderStyle.SINGLE, size: 4, color: "CCCCCC" },
};

function metaCell(text, width) {
  return new TableCell({
    borders: metaBorder,
    width: { size: width, type: WidthType.DXA },
    shading: { type: ShadingType.CLEAR, fill: "F5F5F5" },
    children: [
      new Paragraph({
        spacing: { before: 60, after: 60 },
        children: [new TextRun({ text, font: "Calibri", size: 20 })],
      }),
    ],
  });
}

async function main() {
  const children = [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 80 },
      children: [new TextRun({ text: "College of Computer Studies", font: "Calibri", bold: true, size: 28 })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [new TextRun({ text: "Laboratory Exercise No. 1", font: "Calibri", bold: true, size: 26 })],
    }),
    new Table({
      width: { size: 9360, type: WidthType.DXA },
      columnWidths: [4680, 4680],
      rows: [
        new TableRow({
          children: [
            metaCell("Topic: Image Manipulation", 4680),
            metaCell("Week No.: 1 - 2", 4680),
          ],
        }),
        new TableRow({
          children: [
            metaCell("Course Code: CSST106", 4680),
            metaCell("Term: 1st Semester", 4680),
          ],
        }),
        new TableRow({
          children: [
            metaCell("Course Title: Perception and Computer Vision", 4680),
            metaCell("Academic Year: 2026-2027", 4680),
          ],
        }),
      ],
    }),
    p(""),
    h("Laboratory Activity: Introduction to Computer Vision"),
    h("Objective", HeadingLevel.HEADING_2),
    p(
      "To familiarize students with the concept of computer vision, understand how digital images are represented and manipulated, and perform basic image operations using OpenCV."
    ),
    h("Materials Needed", HeadingLevel.HEADING_2),
    p("Computer with Python and OpenCV library installed"),
    p("Sample images (color and grayscale)"),
    h("Activity Steps", HeadingLevel.HEADING_2),
    h("Part 1: Understanding Digital Images", HeadingLevel.HEADING_2),
    p("Introduction (Brief Lecture)"),
    p("Explain what an image is in computer vision (a 2D/3D array of pixel values)."),
    p("Discuss color spaces: grayscale vs. color images."),
    p("Introduce image representation (pixel intensity, channels, resolution)."),
    p("Hands-on Exercise: Load and Explore an Image"),
    p("Load a color image using OpenCV (cv2.imread)."),
    p("Display the image (cv2.imshow) and print its shape (img.shape)."),
    p("Identify the dimensions (height, width, channels) and explain the BGR color ordering."),
    p("Convert the image to grayscale and display the grayscale image."),
    p("Explore Image Properties"),
    p("Examine pixel values at specific coordinates."),
    p("Change a pixel's color to a new value and observe the change."),
    h("Part 2: Basic Image Operations", HeadingLevel.HEADING_2),
    p("Image Manipulation"),
    p("Crop a region of interest (ROI) from the image."),
    p("Resize the image to a smaller or larger dimension."),
    p("Rotate the image by 90 degrees."),
    h("Summary Discussion", HeadingLevel.HEADING_2),
    p("How images are digitally represented and manipulated."),
    p("The significance of color channels and pixel values."),
    p("Real-life applications of computer vision involving image processing."),
    h("Activities to be passed on a Hardcopy", HeadingLevel.HEADING_2),
    p(
      "Make a short report describing the steps performed, what was learned about image representation and manipulation."
    ),
    p("Screenshots of original, grayscale, and manipulated images."),

    // ===== COMPLETED RESULTS =====
    h("Completed Laboratory Results (OpenCV)"),
    p(
      "The following section documents the hands-on execution of Laboratory Exercise No. 1 using Python and OpenCV. All screenshots below were generated from the Lab 1 demo sample image."
    ),

    h("1. Short report — steps performed", HeadingLevel.HEADING_2),
    p(
      "Step 1 — Load: The color sample was loaded with cv2.imread (BGR). Image shape printed as (240, 320, 3): height 240, width 320, 3 channels."
    ),
    p(
      "Step 2 — Color order: OpenCV stores pixels as Blue-Green-Red (BGR). For display in standard RGB viewers, channels were converted with cv2.cvtColor(..., COLOR_BGR2RGB)."
    ),
    p(
      "Step 3 — Grayscale: The image was converted with cv2.cvtColor(..., COLOR_BGR2GRAY), producing a 2D intensity array (240, 320)."
    ),
    p(
      "Step 4 — Pixel inspection: At coordinate (x=40, y=40), the BGR pixel was [255, 0, 0] (pure blue). It was changed to [0, 255, 255] (yellow in BGR) to observe a local color edit."
    ),
    p(
      "Step 5 — Crop: ROI image[20:110, 20:150] extracted a 90×130 region from the upper-left color block."
    ),
    p(
      "Step 6 — Resize: The image was scaled to 160×120 using cv2.resize with INTER_AREA interpolation."
    ),
    p(
      "Step 7 — Rotate: The image was rotated 90° clockwise with cv2.rotate(..., ROTATE_90_CLOCKWISE), resulting in shape (320, 240, 3)."
    ),

    h("2. What was learned", HeadingLevel.HEADING_2),
    p(
      "Digital images are numeric arrays of pixel values. Color images use multiple channels; OpenCV defaults to BGR ordering, which matters when interpreting or displaying colors. Grayscale collapses color into a single intensity channel. Cropping selects a spatial ROI; resize changes resolution; rotation changes orientation and may swap height/width. These operations are the foundation for later CV topics such as feature extraction and object detection."
    ),

    h("3. Screenshots — original, grayscale, and manipulated images", HeadingLevel.HEADING_2),
    ...imgPara("01_original.png", "Figure 1. Original color image (BGR loaded by OpenCV, shown as RGB).", 420, 315),
    ...imgPara("02_grayscale.png", "Figure 2. Grayscale conversion (cv2.COLOR_BGR2GRAY).", 420, 315),
    ...imgPara(
      "03_pixel_edit.png",
      "Figure 3. Pixel edit — coordinate (40,40) set to BGR (0,255,255) yellow.",
      420,
      315
    ),
    ...imgPara("04_cropped.png", "Figure 4. Cropped ROI image[20:110, 20:150] → shape (90, 130, 3).", 280, 194),
    ...imgPara("05_resized.png", "Figure 5. Resized to 160×120 (INTER_AREA).", 320, 240),
    ...imgPara("06_rotated.png", "Figure 6. Rotated 90° clockwise → shape (320, 240, 3).", 315, 420),

    h("4. Observed values", HeadingLevel.HEADING_2),
    labelValue("Original shape:", "(240, 320, 3) — BGR (OpenCV default)"),
    labelValue("Grayscale shape:", "(240, 320)"),
    labelValue("Pixel (40, 40) before:", "BGR [255, 0, 0]"),
    labelValue("Pixel (40, 40) after:", "BGR [0, 255, 255]"),
    labelValue("Cropped shape:", "(90, 130, 3)"),
    labelValue("Resized shape:", "(120, 160, 3)"),
    labelValue("Rotated shape:", "(320, 240, 3)"),

    p(""),
    p(
      "This introduction activity provides a hands-on understanding of fundamental concepts in computer vision and prepares students for more advanced topics like feature extraction and object detection."
    ),
    p("Status: Laboratory Exercise No. 1 completed with OpenCV results embedded in this document."),
  ];

  const doc = new Document({
    styles: {
      default: {
        document: {
          styles: [
            {
              id: "Normal",
              run: { font: "Calibri", size: 22 },
            },
          ],
        },
        heading1: {
          run: { font: "Calibri", size: 28, bold: true },
          paragraph: { spacing: { before: 280, after: 140 }, keepNext: true },
        },
        heading2: {
          run: { font: "Calibri", size: 24, bold: true },
          paragraph: { spacing: { before: 220, after: 100 }, keepNext: true },
        },
      },
    },
    sections: [
      {
        properties: {
          page: {
            size: { width: 12240, height: 15840 },
            margin: { top: 720, right: 720, bottom: 720, left: 720 },
          },
        },
        children,
      },
    ],
  });

  const buffer = await Packer.toBuffer(doc);
  fs.mkdirSync(path.dirname(OUT_PROJECT), { recursive: true });
  fs.writeFileSync(OUT_PROJECT, buffer);
  console.log("Wrote", OUT_PROJECT, buffer.length);

  if (OUT_DOWNLOADS && fs.existsSync(path.dirname(OUT_DOWNLOADS))) {
    fs.writeFileSync(OUT_DOWNLOADS, buffer);
    console.log("Wrote", OUT_DOWNLOADS, buffer.length);
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
