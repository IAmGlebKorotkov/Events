namespace EventsAPI.DTOs.Companies
{
    public class CompanyDto
    {
        public Guid Id { get; set; }
        public string Name { get; set; }
        public int ManagersCount { get; set; }
        public int EventsCount { get; set; }
    }
}