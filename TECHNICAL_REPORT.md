# BioShock 3D: mobile asset reconstruction and browser visualisation

Research preview v8 — 24 December 2026

## Abstract
This project reconstructs meshes, texture atlases and selected skeletal animations from proprietary feature-phone BioShock 3D assets. A Python offline extraction pipeline feeds a standalone WebGL viewer. The implementation is empirical, not an official specification or emulator.

## Corpus and findings
The initial study compared nine release builds. Seven BMP builds shared identical Bouncer geometry and texture data; two OpenGL ES builds (LG VX10000 v1.5.1.6 and LG MX8700 v1.6.1.1) shared higher-detail assets. Samsung U350 v1.1.1.1 and LG VX10000 v1.5.1.6 are representative builder inputs. Screen resolution alone does not predict asset tier.

| Bouncer | BMP | OpenGL ES |
|---|---:|---:|
| Model payload bytes | 5,706 | 25,022 |
| Vertex records | 205 | 946 |
| Triangles | 200 | 724 |
| Texture dimensions | 64 × 64 | 128 × 128 |
| Named skeletal records | 20 | 20 |

The triangle ratio is 3.62; texture pixel count is four times greater. Vertex records may include UV seam duplicates. Atlas layouts differ. Earlier comparison found 49 differing models among 102 matching filenames; the builder does not rerun that historical comparison.

## Archive format
Integers are little-endian. The archive entry count is u32 at offset 4; directory starts at offset 8. Each record is interpreted as u16, u32, u32 payload size, u32 name length, ASCII name bytes, u32 entry offset. Payload starts eight bytes after that offset. Unknown fields are not assigned semantics. Duplicate names resolve by last occurrence. ZIP members are read without executing game binaries.

## M3D mesh decoding
Vertex count is u32 at entry-relative offset 52 + byte[19]. Stride is 14 + 3 × byte[count_offset − 4], accepted only for 14 or 17 bytes. Each record starts with three signed 32-bit coordinates; final two bytes are UV components divided by 255. Intermediate bytes remain uninterpreted. After the vertex array, a u16 triangle count precedes three u16 indices per triangle. Counts, bounds and indices are checked. This is a heuristic, not a universal parser.

Skeleton records are sought after triangles using the Bip_ prefix. A record comprises u16 ID, u16 parent, u8 name length, ASCII name and two u16 inclusive vertex-range endpoints. 0xffff/0xffff denotes no assigned range. Sequential IDs and valid ranges are required. The smallest overlapping range owns the vertex, avoiding double application; weighted skinning and bind matrices are not established.

## A3D animation decoding
Supported header has a3d at entry offsets 9–11. At 16 + byte[15] read u8 frame rate, u16 frame count and u16 track count. Each track begins with u16 bone ID followed by rotation, translation and scale channels. Each channel begins with u32 key count. First key has implicit time zero; subsequent keys carry u16 frame time. Rotation and scale use three i16 values; translation uses three i32 values. Accepted trailing lengths are 0, 4 or 8 bytes. ANI and unsupported A3D clips are catalogued for local export, not played.

## Runtime architecture
Python uses Pillow to convert BMP/PNG textures into PNG data URLs and serialises meshes and animations into an HTML template. WebGL draws indexed triangles with UV shader, nearest-neighbour sampling and depth testing. Solid and wireframe modes are available. No network is required after generation.

Translation and scale are linearly interpolated; Euler keys are converted to quaternions and interpolated along the shortest arc (SLERP, normalised linear interpolation near coincident orientations). Assumed angular unit is pi/32768 radians; scale is divided by 255. Default Euler order XYZ, six orders and sign reversal are exposed. Bone-local transforms compose through parent chains. Missing tracks use identity. Entirely zero scale channels use unit scale to avoid the invisible Little Sister syringe clip; this is a preview heuristic, not confirmed engine behaviour.

Camera normalises using initial pose bounds, retaining scale during playback. Follow mode tracks animated bounding-box centre rather than root bone. Pointer events support orbit and pinch zoom; wheel zoom also supported. Y-up and vertical UV inversion are defaults based on user feedback. Related decoded moving clips are preferred, then idle/standing/alert names; playback starts automatically. Compatibility is a bone-ID overlap heuristic.

## Validation and coverage
The consolidated builder was exercised against the supplied archive: 98 BMP and 121 OpenGL ES structurally accepted models, 57 and 64 textures, 48 and 47 decoded clips, and 122 and 152 raw animation entries respectively. Earlier v8 contained 96 and 120 models; the consolidated parser accepts three additional candidates and changes one mesh per tier, requiring visual validation. Bouncer counts and skeleton records match v8. Generated JavaScript passed Node syntax checking. No automated browser rendering or device compatibility tests were performed.

## Limitations and future work
Original lighting, multi-material meshes, additional geometry layouts, weighted skinning, bind matrices, full ANI decoding and precise rotation conventions remain unresolved. Some accepted meshes or clips may render incorrectly. Loop boundaries can still snap; bounding-box following can react to extreme limb motion. Future work: synthetic parser fixtures, per-clip diagnostics, original hardware reference screenshots, root-motion tracking and validated interchange exporter.

## Distribution and provenance
Original release builds: https://archive.org/details/bioshock3d_mobile (user-supplied link). No original game binaries, textures, meshes or animation data are distributed in public source. Generate a local viewer from lawfully obtained input files; do not commit generated asset-bearing HTML. BioShock and original assets belong to their respective rights holders. No affiliation or endorsement is implied.
