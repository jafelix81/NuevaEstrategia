import unittest
from research.phase749_form4_v55_owner_link_xsd_audit import analyze_xsd_documents, compare_xsd_versions, is_xsd_path, extract_schema_inventory

NS = "http://www.w3.org/2001/XMLSchema"

def xsd(body):
    return (f'<xs:schema xmlns:xs="{NS}" xmlns:tns="urn:test" targetNamespace="urn:test">{body}</xs:schema>').encode()

class SchemaAuditTests(unittest.TestCase):
    def test_separate_owner_and_transaction_siblings_no_link(self):
        doc=xsd("""
          <xs:element name="ownershipDocument"><xs:complexType><xs:sequence>
            <xs:element name="reportingOwner" type="tns:ReportingOwnerType" maxOccurs="unbounded"/>
            <xs:element name="nonDerivativeTable" type="tns:NonDerivativeTableType"/>
          </xs:sequence></xs:complexType></xs:element>
          <xs:complexType name="ReportingOwnerType"><xs:sequence>
            <xs:element name="reportingOwnerId" type="tns:ReportingOwnerIdType"/>
          </xs:sequence></xs:complexType>
          <xs:complexType name="NonDerivativeTableType"><xs:sequence>
            <xs:element name="nonDerivativeTransaction" type="tns:NonDerivativeTransactionType" maxOccurs="unbounded"/>
          </xs:sequence></xs:complexType>
          <xs:complexType name="NonDerivativeTransactionType"><xs:sequence>
            <xs:element name="transactionDate" type="xs:string"/>
            <xs:element name="transactionAmounts" type="xs:string"/>
          </xs:sequence></xs:complexType>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertFalse(a["schema_owner_link_found"])
        self.assertEqual(len(a["reporting_owner_paths"]),2)
        self.assertTrue(any(x["path"].endswith("element:reportingOwner") for x in a["reporting_owner_paths"]))
        self.assertEqual(len(a["transaction_paths"]),1)

    def test_direct_owner_cik_under_transaction_is_detected(self):
        doc=xsd("""
          <xs:complexType name="NonDerivativeTransactionType"><xs:sequence>
            <xs:element name="reportingOwnerCik" type="xs:string"/>
          </xs:sequence></xs:complexType>
          <xs:element name="nonDerivativeTransaction" type="tns:NonDerivativeTransactionType"/>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertTrue(a["schema_owner_link_found"])
        self.assertEqual(len(a["transaction_owner_link_candidates"]),1)

    def test_ownership_nature_is_not_an_owner_identity_link(self):
        doc=xsd("""
          <xs:complexType name="NONDERIVATIVE_TRANSACTION"><xs:sequence>
            <xs:element name="ownershipNature" type="tns:OWNERSHIP_NATURE"/>
          </xs:sequence></xs:complexType>
          <xs:complexType name="OWNERSHIP_NATURE"><xs:sequence>
            <xs:element name="directOrIndirectOwnership" type="xs:string"/>
          </xs:sequence></xs:complexType>
          <xs:element name="nonDerivativeTransaction" type="tns:NONDERIVATIVE_TRANSACTION"/>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertFalse(a["schema_owner_link_found"])
        self.assertEqual(a["transaction_owner_link_candidates"],[])

    def test_reporting_owner_object_nested_under_transaction_is_detected(self):
        doc=xsd("""
          <xs:complexType name="NONDERIVATIVE_TRANSACTION"><xs:sequence>
            <xs:element name="owner" type="tns:REPORTING_OWNER"/>
          </xs:sequence></xs:complexType>
          <xs:complexType name="REPORTING_OWNER"><xs:sequence>
            <xs:element name="reportingOwnerId" type="xs:string"/>
          </xs:sequence></xs:complexType>
          <xs:element name="nonDerivativeTransaction" type="tns:NONDERIVATIVE_TRANSACTION"/>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertTrue(a["schema_owner_link_found"])
        self.assertEqual(len(a["transaction_owner_link_candidates"]),1)

    def test_owner_reference_in_underscore_transaction_type_is_detected(self):
        doc=xsd("""
          <xs:complexType name="NONDERIVATIVE_TRANSACTION"><xs:sequence>
            <xs:element name="rptOwnerCik" type="xs:string"/>
          </xs:sequence></xs:complexType>
          <xs:element name="nonDerivativeTransaction" type="tns:NONDERIVATIVE_TRANSACTION"/>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertTrue(a["schema_owner_link_found"])
        self.assertEqual(len(a["transaction_owner_link_candidates"]),1)

    def test_idref_under_transaction_is_detected(self):
        doc=xsd("""
          <xs:complexType name="NonDerivativeTransactionType"><xs:attribute name="ownerReference" type="xs:IDREF"/></xs:complexType>
          <xs:element name="nonDerivativeTransaction" type="tns:NonDerivativeTransactionType"/>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertTrue(a["schema_owner_link_found"])
        self.assertEqual(len(a["transaction_idref_candidates"]),1)

    def test_keyref_from_transaction_to_owner_key_is_detected(self):
        doc=xsd("""
          <xs:element name="ownershipDocument">
            <xs:complexType><xs:sequence>
              <xs:element name="reportingOwner" maxOccurs="unbounded"/>
              <xs:element name="nonDerivativeTransaction" maxOccurs="unbounded"/>
            </xs:sequence></xs:complexType>
            <xs:key name="reportingOwnerKey"><xs:selector xpath=".//reportingOwner"/><xs:field xpath="reportingOwnerId/rptOwnerCik"/></xs:key>
            <xs:keyref name="transactionOwnerRef" refer="tns:reportingOwnerKey">
              <xs:selector xpath=".//nonDerivativeTransaction"/><xs:field xpath="@reportingOwnerRef"/>
            </xs:keyref>
          </xs:element>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertTrue(a["schema_owner_link_found"])
        self.assertEqual(len(a["transaction_keyref_candidates"]),1)

    def test_annotation_mentions_are_not_schema_link(self):
        doc=xsd("""
          <xs:complexType name="NonDerivativeTransactionType"><xs:annotation><xs:documentation>
            A reportingOwner may be described elsewhere.
          </xs:documentation></xs:annotation><xs:sequence>
            <xs:element name="transactionDate" type="xs:string"/>
          </xs:sequence></xs:complexType>
          <xs:element name="nonDerivativeTransaction" type="tns:NonDerivativeTransactionType"/>
        """)
        a=analyze_xsd_documents([("fixture.xsd",doc)])
        self.assertFalse(a["schema_owner_link_found"])

    def test_xsd_suffix_variants_are_recognized(self):
        self.assertTrue(is_xsd_path("ownership4Document.xsd"))
        self.assertTrue(is_xsd_path("ownership4Document.xsd.xml"))
        self.assertTrue(is_xsd_path("nested/ownershipCommon.xsd.txt"))
        self.assertFalse(is_xsd_path("ownershipxmltechspec.pdf"))

    def test_nested_schema_zip_is_recursively_inventoried(self):
        import io, zipfile
        inner=io.BytesIO()
        with zipfile.ZipFile(inner,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("ownership4Document.xsd.xml", f'<xs:schema xmlns:xs="{NS}"><xs:element name="nonDerivativeTransaction"/></xs:schema>')
        outer=io.BytesIO()
        with zipfile.ZipFile(outer,"w",zipfile.ZIP_DEFLATED) as z:
            z.writestr("EDGAR Reduced Content XML Schema Files.zip",inner.getvalue())
        files,docs=extract_schema_inventory(outer.getvalue())
        self.assertEqual(len(docs),1)
        self.assertIn("!/",docs[0][0])
        self.assertEqual(len(files),2)

    def test_parse_errors_are_retained(self):
        a=analyze_xsd_documents([("bad.xsd",b"<not-closed>")])
        self.assertEqual(a["parse_errors"][0]["file"],"bad.xsd")
        self.assertFalse(a["schema_owner_link_found"])

    def test_xsd_version_comparison_detects_changed_file(self):
        def result(path,h):
            return {"status":"DOWNLOADED_AND_CRC_VALID","xsd_files":[{"path":path,"sha256":h}]}
        out=compare_xsd_versions({
            "v5.4":result("old/a.xsd","a"),
            "v5.5":result("EDGAR Reduced Content XML Schema Files.zip!/a.xsd","b"),
            "v5.6-draft":result("EDGAR Ownership XML Technical Specification/EDGAR Reduced Content XML Schema Files/a.xsd","c")
        })
        self.assertEqual(out["v5.4_vs_v5.5"]["changed_xsd_files"],["a.xsd"])
        self.assertEqual(out["v5.5_vs_v5.6-draft"]["changed_xsd_files"],["a.xsd"])

if __name__=="__main__":
    unittest.main()
