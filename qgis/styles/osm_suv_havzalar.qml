<!DOCTYPE qgis PUBLIC 'http://mrcc.com/qgis.dtd' 'SYSTEM'>
<qgis version="3.34.0-Prizren" styleCategories="Symbology|Labeling|Rendering" labelsEnabled="1" hasScaleBasedVisibilityFlag="0" minScale="1e+08" maxScale="0">
  <renderer-v2 type="RuleRenderer" forceraster="0" symbollevels="0" enableorderby="0" referencescale="-1">
    <rules key="{5af7635d-b4f1-5b9c-9b5f-3144c40159bd}">
      <rule key="{f0919cc6-5a63-5720-9d70-e0bc2b1bd708}" symbol="0" label="Botqoqlik" filter="&quot;tur&quot; = 'botqoqlik'" />
      <rule key="{0b2f5f4e-e48d-530b-948d-9de034a0e0b7}" symbol="1" label="Suv havzalari" filter="&quot;tur&quot; &lt;&gt; 'botqoqlik'" />
    </rules>
    <symbols>
      <symbol type="fill" alpha="1" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10" name="0">
        <layer class="SimpleFill" enabled="1" locked="0" pass="0">
          <Option type="Map">
            <Option name="border_width_map_unit_scale" type="QString" value="3x:0,0,0,0,0,0" />
            <Option name="color" type="QString" value="190,215,225,160" />
            <Option name="joinstyle" type="QString" value="round" />
            <Option name="offset" type="QString" value="0,0" />
            <Option name="offset_unit" type="QString" value="MM" />
            <Option name="outline_color" type="QString" value="150,185,200,255" />
            <Option name="outline_style" type="QString" value="solid" />
            <Option name="outline_width" type="QString" value="0.1" />
            <Option name="outline_width_unit" type="QString" value="MM" />
            <Option name="style" type="QString" value="solid" />
          </Option>
        </layer>
      </symbol>
      <symbol type="fill" alpha="1" clip_to_extent="1" force_rhr="0" is_animated="0" frame_rate="10" name="1">
        <layer class="SimpleFill" enabled="1" locked="0" pass="0">
          <Option type="Map">
            <Option name="border_width_map_unit_scale" type="QString" value="3x:0,0,0,0,0,0" />
            <Option name="color" type="QString" value="150,195,240,255" />
            <Option name="joinstyle" type="QString" value="round" />
            <Option name="offset" type="QString" value="0,0" />
            <Option name="offset_unit" type="QString" value="MM" />
            <Option name="outline_color" type="QString" value="80,140,210,255" />
            <Option name="outline_style" type="QString" value="solid" />
            <Option name="outline_width" type="QString" value="0.15" />
            <Option name="outline_width_unit" type="QString" value="MM" />
            <Option name="style" type="QString" value="solid" />
          </Option>
        </layer>
      </symbol>
    </symbols>
  </renderer-v2>
  <labeling type="rule-based">
    <rules key="{9b583285-fcc3-5af6-8bd0-52143690d02b}">
      <rule key="{13c0527d-d7f8-5e6e-9e00-95ccfd8ff3af}" filter="&quot;maydon_km2&quot; &gt; 5" scalemaxdenom="3000000">
        <settings calloutType="simple">
          <text-style fieldName="nomi" isExpression="0" fontFamily="Arial" namedStyle="Regular" fontSize="8" fontSizeUnit="Point" fontWeight="50" fontItalic="1" fontUnderline="0" fontStrikeout="0" textColor="30,90,170,255" textOpacity="1" capitalization="0" multilineHeight="1" multilineHeightUnit="Percentage" blendMode="0" allowHtml="0" fontLetterSpacing="0" fontWordSpacing="0" previewBkgrdColor="255,255,255,255" textOrientation="horizontal" legendString="Aa" fontKerning="1" useSubstitutions="0">
            <families />
            <text-buffer bufferDraw="1" bufferSize="0.8" bufferSizeUnits="MM" bufferColor="255,255,255,255" bufferOpacity="0.85" bufferNoFill="1" bufferJoinStyle="128" bufferBlendMode="0" />
          </text-style>
          <text-format wrapChar="" autoWrapLength="0" useMaxLineLengthForAutoWrap="1" multilineAlign="3" addDirectionSymbol="0" formatNumbers="0" decimals="3" plussign="0" reverseDirectionSymbol="0" placeDirectionSymbol="0" leftDirectionSymbol="&lt;" rightDirectionSymbol="&gt;" />
          <placement placement="1" placementFlags="10" dist="0" distUnits="MM" priority="5" centroidInside="1" centroidWhole="0" fitInPolygonOnly="0" offsetType="0" quadOffset="4" xOffset="0" yOffset="0" offsetUnits="MM" rotationAngle="0" maxCurvedCharAngleIn="25" maxCurvedCharAngleOut="-25" repeatDistance="0" repeatDistanceUnits="MM" overrunDistance="0" overrunDistanceUnit="MM" lineAnchorPercent="0.5" lineAnchorType="0" lineAnchorClipping="0" lineAnchorTextPoint="CenterOfText" layerType="UnknownGeometry" geometryGenerator="" geometryGeneratorEnabled="0" geometryGeneratorType="PointGeometry" polygonPlacementFlags="2" allowDegraded="0" prioritization="PreferCloser" overlapHandling="PreventOverlap" />
          <rendering scaleVisibility="0" scaleMin="0" scaleMax="0" obstacle="1" obstacleType="1" obstacleFactor="1" zIndex="0" mergeLines="0" labelPerPart="0" upsidedownLabels="0" limitNumLabels="0" maxNumLabels="2000" minFeatureSize="0" drawLabels="1" fontLimitPixelSize="0" fontMinPixelSize="3" fontMaxPixelSize="10000" displayAll="0" unplacedVisibility="0" />
          <dd_properties>
            <Option type="Map">
              <Option name="name" type="QString" value="" />
              <Option name="properties" />
              <Option name="type" type="QString" value="collection" />
            </Option>
          </dd_properties>
        </settings>
      </rule>
    </rules>
  </labeling>
  <blendMode>0</blendMode>
  <featureBlendMode>0</featureBlendMode>
  <layerOpacity>1</layerOpacity>
  <layerGeometryType>2</layerGeometryType>
</qgis>